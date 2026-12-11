from mininet.topo import Topo


class MeshTopo(Topo):
    "Mesh topology of n switches."

    def build(self, n=6, **link_opts):
        if n % 2 != 0:
            raise ValueError("Mesh topology needs an even number of switches")
        
        if n < 3 :
            raise ValueError("Mesh topology requires at least 3 switches")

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

        for i in range(1, n // 2 + 1):
            self.addLink(f"s{i}", f"s{i + n // 2}", **link_opts)


topos = {"mesh": MeshTopo}