action mac_learning_table_action(bit<16> mac_learning_table_port_id,
                                 bit<16> mac_learning_table_aging_timer) {}


table mac_learning_table {
        key = {
            src_mac: exact;
            vlan_id: exact;
        }
        actions = {
            mac_learning_table_action;
        }
        size = 8192;
    }


action ipv4_host_table_action(bit<16> ipv4_host_table_next_hop_id,
                              bit<16> ipv4_host_table_vrf_id,
                              bit<32> ipv4_host_table_mac_da) {}


table ipv4_host_table {
        key = {
            dst_ip: exact;
        }
        actions = {
            ipv4_host_table_action;
        }
        size = 65536;
    }


action vlan_translation_table_action(bit<12> vlan_translation_table_output_vlan_id) {}


table vlan_translation_table {
        key = {
            input_vlan_id: exact;
        }
        actions = {
            vlan_translation_table_action;
        }
        size = 4096;
    }
