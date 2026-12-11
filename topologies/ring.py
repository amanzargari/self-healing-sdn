from mininet.topo import Topo


class RingTopo(Topo):
    "Ring topology of n switches."

    def build(self, n=4, **link_opts):
        if n < 3 :
            raise ValueError("Ring topology requires at least 3 switches")

        for i in range(1, n+1):
            host = self.addHost(f"h{i}", 
                                mac=f"00:00:00:00:00:{i:02x}", 
                                ip=f"10.0.0.{i}/24")
            
            switch = self.addSwitch(f"s{i}", 
                                    dpid=f"{i:016x}")

            self.addLink(host, switch)

        for i in range(1, n+1):
            switch1 = f"s{i}"
            switch2 = f"s{(i % n) + 1}"
            self.addLink(switch1, switch2, **link_opts)

topos = {"ring": RingTopo}