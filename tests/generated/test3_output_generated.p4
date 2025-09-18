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
    bit<4> key_field;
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

action zero_table_ingress_action(bit<4> zero_table_ingress_result_field) {}


table zero_table_ingress {
        key = {
            meta.key_field: exact;
        }
        actions = {
            zero_table_ingress_action;
        }
        size = 0;
    }


apply {
  zero_table_ingress.apply();
}  

}

control MyEgress(inout headers hdr, inout metadata meta, inout standard_metadata_t standard_metadata) {

action zero_table_egress_action(bit<4> zero_table_egress_result_field) {}


table zero_table_egress {
        key = {
            meta.key_field: exact;
        }
        actions = {
            zero_table_egress_action;
        }
        size = 0;
    }


apply {
  zero_table_egress.apply();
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
