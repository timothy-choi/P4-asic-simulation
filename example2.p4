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
    bit<8>   logical_interface_table_digest_profile_index;
    bit<17>  lpm_table_index;
    bit<16>  resolved_logical_if_index;
    bit<1>   parser1_ipv4_or_ipv6;
    bit<15>  logical_interface_table_vrf;
    bit<128> parser1_dest_ip;
    bit<3>   lpm_table_index_type;
    bit<8>   lpm_table_packet_action;
    bit<32>  digest_result;
    bit<12>  final_next_hop_id;
    bit<6>   src_port;
    bit<6>   port_table_logical_port_number;
    bit<12>  parser1_outer_vlan;
    bit<6>   output_port_index;
    bit<16>  neighbor_index;
    bit<12>  egress_router_interface;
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

action digest_profile_table_action(bit<40> digest_profile_table_digest_profile) {}


table digest_profile_table {
        key = {
            meta.logical_interface_table_digest_profile_index: exact;
        }
        actions = {
            digest_profile_table_action;
        }
        size = 256;
    }


action ecmp_group_descriptor_table_action(bit<19> ecmp_group_descriptor_table_ecmp_member_index,
                                          bit<16> ecmp_group_descriptor_table_ecmp_group_size,
                                          bit<1> ecmp_group_descriptor_table_ecmp_mode) {}


table ecmp_group_descriptor_table {
        key = {
            meta.lpm_table_index: exact;
        }
        actions = {
            ecmp_group_descriptor_table_action;
        }
        size = 32768;
    }


action logical_interface_table_action(bit<1> logical_interface_table_vlan_member_admit,
                                      bit<48> logical_interface_table_my_mac,
                                      bit<15> logical_interface_table_vrf,
                                      bit<8> logical_interface_table_logical_if_counter_id,
                                      bit<12> logical_interface_table_L3_interface_index,
                                      bit<1> logical_interface_table_allow_ipv4_unicast,
                                      bit<1> logical_interface_table_allow_ipv6_unicast,
                                      bit<8> logical_interface_table_digest_profile_index,
                                      bit<8> logical_interface_table_qos_source,
                                      bit<8> logical_interface_table_qos_profile) {}


table logical_interface_table {
        key = {
            meta.resolved_logical_if_index: exact;
        }
        actions = {
            logical_interface_table_action;
        }
        size = 12288;
    }


action lpm_table_action(bit<17> lpm_table_index,
                        bit<3> lpm_table_index_type,
                        bit<8> lpm_table_packet_action,
                        bit<4> lpm_table_acl_metadata) {}


table lpm_table {
        key = {
            meta.parser1_ipv4_or_ipv6: exact;
            meta.logical_interface_table_vrf: exact;
            meta.parser1_dest_ip: lpm;
        }
        actions = {
            lpm_table_action;
        }
        size = 1048576;
    }


action next_hop_group_member_table_action(bit<1> next_hop_group_member_table_routing_strategy_type,
                                          bit<16> next_hop_group_member_table_group_members,
                                          bit<16> next_hop_group_member_table_next_hop_id) {}


table next_hop_group_member_table {
        key = {
            meta.lpm_table_index: exact;
            meta.lpm_table_index: exact;
            meta.lpm_table_index_type: exact;
            meta.lpm_table_packet_action: exact;
            meta.digest_result: exact;
        }
        actions = {
            next_hop_group_member_table_action;
        }
        size = 4096;
    }


action next_hop_table_action(bit<4> next_hop_table_type_of_next_hop,
                             bit<12> next_hop_table_egress_router_interface,
                             bit<13> next_hop_table_destination_port,
                             bit<16> next_hop_table_neighbor_index,
                             bit<16> next_hop_table_tunnel_index,
                             bit<1> next_hop_table_tunnel_pkt,
                             bit<1> next_hop_table_srv6_shift_or_term_re_encap) {}


table next_hop_table {
        key = {
            meta.final_next_hop_id: exact;
        }
        actions = {
            next_hop_table_action;
        }
        size = 4096;
    }


action port_table_action(bit<16> port_table_logical_if,
                         bit<1> port_table_port_plus_vlan_en,
                         bit<6> port_table_logical_port_number) {}


table port_table {
        key = {
            meta.src_port: exact;
        }
        actions = {
            port_table_action;
        }
        size = 64;
    }


action port_vlan_table_action(bit<16> port_vlan_table_logical_if) {}


table port_vlan_table {
        key = {
            meta.port_table_logical_port_number: exact;
            meta.parser1_outer_vlan: exact;
        }
        actions = {
            port_vlan_table_action;
        }
        size = 12288;
    }


apply {
  digest_profile_table.apply();
  ecmp_group_descriptor_table.apply();
  logical_interface_table.apply();
  lpm_table.apply();
  next_hop_group_member_table.apply();
  next_hop_table.apply();
  port_table.apply();
  port_vlan_table.apply();
}  

}

control MyEgress(inout headers hdr, inout metadata meta, inout standard_metadata_t standard_metadata) {

action egress_port_table_action(bit<6> egress_port_table_port_attributes,
                                bit<1> egress_port_table_drop,
                                bit<1> egress_port_table_sflow,
                                bit<32> egress_port_table_default_port_vlan) {}


table egress_port_table {
        key = {
            meta.output_port_index: exact;
        }
        actions = {
            egress_port_table_action;
        }
        size = 4096;
    }


action neighbor_entry_table_action(bit<48> neighbor_entry_table_destination_mac_address) {}


table neighbor_entry_table {
        key = {
            meta.neighbor_index: exact;
        }
        actions = {
            neighbor_entry_table_action;
        }
        size = 65536;
    }


action router_interface_table_action(bit<48> router_interface_table_destination_ip_address) {}


table router_interface_table {
        key = {
            meta.egress_router_interface: exact;
        }
        actions = {
            router_interface_table_action;
        }
        size = 65536;
    }


apply {
  egress_port_table.apply();
  neighbor_entry_table.apply();
  router_interface_table.apply();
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
                  
