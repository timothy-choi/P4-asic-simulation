// asic_pipeline.p4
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
            

struct metadata {
    bit<8> logical_interface_table_digest_profile_index;
    bit<4> resolved_logical_if_index;
    bit<4> final_next_hop_id;
    bit<2> src_port;
}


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


control MyIngress(inout headers hdr, inout metadata meta, inout standard_metadata_t standard_metadata) {

action digest_profile_table_action(bit<16> digest_profile_table_digest_profile) {}


table digest_profile_table {
        key = {
            meta.logical_interface_table_digest_profile_index: exact;
        }
        actions = {
            digest_profile_table_action;
        }
        size = 4;
    }


action logical_interface_table_action(bit<4> logical_interface_table_vlan_member_admit,
                                      bit<12> logical_interface_table_my_mac) {}


table logical_interface_table {
        key = {
            meta.resolved_logical_if_index: exact;
        }
        actions = {
            logical_interface_table_action;
        }
        size = 8;
    }


apply {
  digest_profile_table.apply();
  logical_interface_table.apply();
}  

}

control MyEgress(inout headers hdr, inout metadata meta, inout standard_metadata_t standard_metadata) {

action next_hop_table_action(bit<4> next_hop_table_type_of_next_hop,
                             bit<4> next_hop_table_next_hop_id) {}


table next_hop_table {
        key = {
            meta.final_next_hop_id: exact;
        }
        actions = {
            next_hop_table_action;
        }
        size = 4;
    }


action port_table_action(bit<4> port_table_logical_if) {}


table port_table {
        key = {
            meta.src_port: exact;
        }
        actions = {
            port_table_action;
        }
        size = 4;
    }


apply {
  next_hop_table.apply();
  port_table.apply();
}  

}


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
) main;
