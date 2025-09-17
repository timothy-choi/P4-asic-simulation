action egress_port_table_action(bit<6> egress_port_table_port_attributes,
                                bit<1> egress_port_table_drop,
                                bit<1> egress_port_table_sflow,
                                bit<32> egress_port_table_default_port_vlan) {}


table egress_port_table {
        key = {
            output_port_index: exact;
        }
        actions = {
            egress_port_table_action;
        }
        size = 4096;
    }


action neighbor_entry_table_action(bit<48> neighbor_entry_table_destination_mac_address) {}


table neighbor_entry_table {
        key = {
            neighbor_index: exact;
        }
        actions = {
            neighbor_entry_table_action;
        }
        size = 65536;
    }


action router_interface_table_action(bit<48> router_interface_table_destination_ip_address) {}


table router_interface_table {
        key = {
            egress_router_interface: exact;
        }
        actions = {
            router_interface_table_action;
        }
        size = 65536;
    }
