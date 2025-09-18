import re
import sys
import textwrap

def open_file(input_file):
    with open(input_file, "r") as infile:
        input_content = infile.read()
    
    return input_content

def parse_key_type(table_type):
    if table_type.lower() == "lpm":
        return "lpm"
    elif table_type.lower() == "hash":
        return "exact"
    else:
        return "exact"
    
def find_all_key_blocks(table):
    keys_with_sizes = {}
    
    key_block_pattern = re.compile(r"KEY:.*?((?:.|\s)*?)(?:$|// RES:)", re.DOTALL)
    
    key_blocks = key_block_pattern.finditer(table)
    
    field_pattern = re.compile(r"\[\s*(\d+)\s*\.\.\s*(\d+)\s*\]\s*:\s*(\w+)", re.DOTALL)
    
    for block_match in key_blocks:
        key_block_text = block_match.group(1)
        
        matches = field_pattern.findall(key_block_text)
        
        for start_bit_str, end_bit_str, name in matches:
            start_bit = int(start_bit_str)
            end_bit = int(end_bit_str)
            size = abs(start_bit - end_bit) + 1
            
            keys_with_sizes[name] = size

    return keys_with_sizes

def parse_table(table):
    name_match = re.match(r'(\w+)', table.strip())
    
    if not name_match:
        return {}
    
    table_name = name_match.group(1)

    type_match = re.search(r'TYPE:\s+(\w+)', table)

    if not type_match:
        return {}
    
    table_type = type_match.group(1)

    size_match = re.search(r'SIZE:\s+(\d+)', table)

    if not size_match:
        return {}
    
    size = size_match.group(1)

    key_matches = re.search(r"KEY:.*?((?:.|\s)*?)(?:$|// RES:|// TABLE:)", table, re.DOTALL)

    if not key_matches:
        return {}
    
    key_block_text = key_matches.group(1)
    
    key_fields = re.findall(r"\[.*?\]\s*:\s*(\w+)", key_block_text)

    key_blocks = find_all_key_blocks(table)

    match_type = parse_key_type(table_type)

    pattern =  r"RES:.*?((?:.|\s)*?)(?:$|// KEY:)"

    res_block_match = re.search(pattern, table, re.DOTALL)

    if not res_block_match:
        return {}

    action_names = re.findall(r"\[\s*(\d+)\s*\.\.\s*(\d+)\s*\]\s*:\s*(\w+)", res_block_match.group(1))

    print(action_names)

    if not action_names:
        return {}

    return {
        "table_name": table_name,
        "table_type": table_type,
        "size": size,
        "key_fields": key_fields,
        "key_blocks": key_blocks,
        "match_type": match_type,
        "actions": action_names,
    }

def build_table(parsed_table_info):
    key_field_list = []
    for i, kf in enumerate(parsed_table_info["key_fields"]):
        if i == len(parsed_table_info["key_fields"]) - 1:
            if parsed_table_info["match_type"] == "lpm":
                key_field_list.append(f"meta.{kf}: lpm;")
            else:
                key_field_list.append(f"meta.{kf}: {parsed_table_info["match_type"]};")
        else:
            if parsed_table_info["match_type"] == "lpm":
                key_field_list.append(f"meta.{kf}: exact;")
            else:
                key_field_list.append(f"meta.{kf}: {parsed_table_info["match_type"]};")
    
    all_keys = "\n            ".join(key_field_list)

    #all_keys = "\n            ".join([f"meta.{kf}: {parsed_table_info["match_type"]};" for i, kf in enumerate(parsed_table_info["key_fields"])])

    action_function_parameters = [f"bit<{abs(int(action[0]) - int(action[1]) + 1)}> {parsed_table_info["table_name"]}_{action[2]}{"," if i < len(parsed_table_info["actions"])-1 else ""}" for i, action in enumerate(parsed_table_info["actions"])]

    prefix = f"action {parsed_table_info['table_name']}_action("

    if len(action_function_parameters) == 1:
        action_def = prefix + action_function_parameters[0] + ")" + " {}"
    else:
        indent = " " * len(prefix)

        param_block = (action_function_parameters[0] + "\n" +
                "\n".join(indent + p for p in action_function_parameters[1:]))

        action_def = prefix + param_block + ") {}"

    p4_table = f"""table {parsed_table_info["table_name"]} {{
        key = {{
            {all_keys}
        }}
        actions = {{
            {"\n            ".join([f"{parsed_table_info["table_name"]}_action;"])}
        }}
        size = {parsed_table_info["size"]};
    }}"""

    return p4_table, action_def

def convert_to_p4(tables_content):
    all_tables = []

    table_names = []

    all_functions = []

    key_blocks = {}

    tables = re.split(r'//\s*TABLE:', tables_content)

    for table in tables:
        if not table.strip():
            continue

        parsed_table_info = parse_table(table)

        if not parsed_table_info:
            continue

        table_names.append(parsed_table_info["table_name"])

        key_blocks.update(parsed_table_info['key_blocks'])

        print(parsed_table_info)

        p4_table_str, action_function_str = build_table(parsed_table_info)

        all_functions.append(action_function_str + "\n")

        all_tables.append(p4_table_str + "\n")
    
    return "\n\n".join([str(x) for pair in zip(all_functions, all_tables) for x in pair]), key_blocks, table_names

    
def write_to_file(p4_filename, p4_tables):
    with open(p4_filename, "w") as outfile:
        outfile.write(p4_tables)

def assemble_file(ingress_p4_tables, egress_p4_tables, key_fields, ingress_table_names, egress_table_names):
    if not ingress_p4_tables or not egress_p4_tables:
        return ""
    headers = """// asic_pipeline.p4
#include <core.p4>
#include <v1model.p4>


// Define packet headers
header ethernet_t {
    bit<48> dstAddr;
    bit<48> srcAddr;
    bit<16> etherType;
}

header ipv4_t {
    bit<4>  version;
    bit<4>  ihl;
    bit<8>  diffserv;
    bit<16> totalLen;
    bit<16> identification;
    bit<3>  flags;
    bit<13> fragOffset;
    bit<8>  ttl;
    bit<8>  protocol;
    bit<16> hdrChecksum;
    bit<32> srcAddr;
    bit<32> dstAddr;
}

// Define packet structure
struct headers {
    ethernet_t ethernet;
    ipv4_t     ipv4;
}
            """
    
    longest_bit_size_str = 0

    for size in key_fields.values():
        bit_str_length = len(f"bit<{size}>")
        if bit_str_length > longest_bit_size_str:
            longest_bit_size_str = bit_str_length

    metadata_lines = []
    for name, size in key_fields.items():
        bit_str = f"bit<{size}>"
        padded_bit_str = bit_str.ljust(longest_bit_size_str)
        
        line = f"    {padded_bit_str} {name};"
        metadata_lines.append(line)

    metadata_struct = "struct metadata {\n" + "\n".join(metadata_lines) + "\n}"

    second_pt = """
// Parser
parser MyParser(packet_in packet,
                out headers hdr,
                inout metadata meta,
                inout standard_metadata_t standard_metadata) {

    state start {
        transition parse_ethernet;
    }

    state parse_ethernet {
        packet.extract(hdr.ethernet);
        transition select(hdr.ethernet.etherType) {
            0x800: parse_ipv4;
            default: accept;
        }
    }

    state parse_ipv4 {
        packet.extract(hdr.ipv4);
        transition accept;
    }
}


// Checksum verification (empty for simplicity)
control MyVerifyChecksum(inout headers hdr, inout metadata meta) {
    apply {  }
}
"""

    ingress_control = "control MyIngress(inout headers hdr, inout metadata meta, inout standard_metadata_t standard_metadata) {\n\n" + ingress_p4_tables + "\n\napply {\n  " + "\n  ".join([f"{table_name}.apply();" for table_name in ingress_table_names]) + "\n}  \n\n}"

    egress_control = "control MyEgress(inout headers hdr, inout metadata meta, inout standard_metadata_t standard_metadata) {\n\n" + egress_p4_tables + "\n\napply {\n  " + "\n  ".join([f"{table_name}.apply();" for table_name in egress_table_names]) + "\n}  \n\n}"


    last_part = """
// Checksum computation (empty for simplicity)
control MyComputeChecksum(inout headers  hdr, inout metadata meta) {
    apply {  }
}



// Deparser
control MyDeparser(packet_out packet, in headers hdr) {
    apply {
        packet.emit(hdr.ethernet);
        packet.emit(hdr.ipv4);
    }
}



// Main control block
V1Switch(
    MyParser(),
    MyVerifyChecksum(),
    MyIngress(),
    MyEgress(),
    MyComputeChecksum(),
    MyDeparser()
) main;"""

    return headers + "\n\n" + metadata_struct + "\n\n" + second_pt + "\n\n" + ingress_control + "\n\n" + egress_control + "\n\n" + last_part + "\n"

if __name__ == "__main__":
    main_filename = sys.argv[3]

    ingress_filename = sys.argv[1]

    ingress_tables_content = open_file(ingress_filename)

    ingress_p4_tables, ingress_key_blocks, ingress_table_names = convert_to_p4(ingress_tables_content)

    egress_filename = sys.argv[2]

    egress_tables_content = open_file(egress_filename)

    egress_p4_tables, egress_key_blocks, egress_table_names = convert_to_p4(egress_tables_content)

    ingress_key_blocks.update(egress_key_blocks)

    updated_file = assemble_file(ingress_p4_tables, egress_p4_tables, ingress_key_blocks, ingress_table_names, egress_table_names)

    if updated_file != "":
        write_to_file(main_filename, updated_file)