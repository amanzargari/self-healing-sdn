import networkx as nx
from ryu.base import app_manager
from ryu.topology import event 
from ryu.controller.handler import set_ev_cls


class TopologyManager(app_manager.RyuApp):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.graph = nx.Graph()

    @set_ev_cls(event.EventSwitchEnter)
    def switch_enter_handler(self, ev):
        switch = ev.switch
        if not self.graph.has_node(switch.dp.id):
            self.graph.add_node(switch.dp.id)
            self.logger.info(f"Switch {switch.dp.id} added to the topology.")
        else:
            self.logger.warning(f"Switch {switch.dp.id} already exists in the topology.")

    @set_ev_cls(event.EventSwitchLeave)
    def switch_leave_handler(self, ev):
        switch = ev.switch
        if self.graph.has_node(switch.dp.id):
            self.graph.remove_node(switch.dp.id)
            self.logger.info(f"Switch {switch.dp.id} removed from the topology.")
        else:
            self.logger.warning(f"Attempted to remove non-existent switch {switch.dp.id} from the topology.")

    @set_ev_cls(event.EventLinkAdd)
    def link_add_handler(self, ev):
        link = ev.link
        src_dpid = link.src.dpid
        dst_dpid = link.dst.dpid
        src_port = link.src.port_no
        dst_port = link.dst.port_no

        self.graph.add_edge(src_dpid, dst_dpid, ports={src_dpid: src_port, dst_dpid: dst_port})
        self.logger.info(f"Link added between switch {src_dpid} port {src_port} and switch {dst_dpid} port {dst_port}.")

    @set_ev_cls(event.EventLinkDelete)
    def link_delete_handler(self, ev):
        link = ev.link
        src_dpid = link.src.dpid
        dst_dpid = link.dst.dpid

        if self.graph.has_edge(src_dpid, dst_dpid):
            self.graph.remove_edge(src_dpid, dst_dpid)
            self.logger.info(f"Link removed between switch {src_dpid} and switch {dst_dpid}.")