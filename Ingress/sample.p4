action digest_profile_table_action(bit<40> digest_profile_table_digest_profile) {}


table digest_profile_table {
        key = {
            logical_interface_table_digest_profile_index: exact;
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
            lpm_table_index: exact;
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
            resolved_logical_if_index: exact;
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
            parser1_ipv4_or_ipv6: lpm;
            logical_interface_table_vrf: lpm;
            parser1_dest_ip: lpm;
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
            lpm_table_index: exact;
            lpm_table_index: exact;
            lpm_table_index_type: exact;
            lpm_table_packet_action: exact;
            digest_result: exact;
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
            final_next_hop_id: exact;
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
            src_port: exact;
        }
        actions = {
            port_table_action;
        }
        size = 64;
    }


action port_vlan_table_action(bit<16> port_vlan_table_logical_if) {}


table port_vlan_table {
        key = {
            port_table_logical_port_number: exact;
            parser1_outer_vlan: exact;
        }
        actions = {
            port_vlan_table_action;
        }
        size = 12288;
    }
