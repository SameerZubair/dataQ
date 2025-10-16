import simpy
import random
from simulation import Node, Link, Packet

class SimulationStats:
    def __init__(self):
        self.packets_sent = 0
        self.packets_received = 0
        self.total_latency = 0
        self.latencies = []

    def record_sent(self):
        self.packets_sent += 1

    def record_received(self, packet, now):
        self.packets_received += 1
        latency = now - packet.creation_time
        self.total_latency += latency
        self.latencies.append(latency)
        print(f"{now:.2f}: Packet {packet.id} received at {packet.destination}. Path: {' -> '.join(packet.path)}. Latency: {latency:.2f}s")


    def print_summary(self):
        print("\n--- Simulation Summary ---")
        print(f"Packets Sent: {self.packets_sent}")
        print(f"Packets Received: {self.packets_received}")
        packet_loss = (self.packets_sent - self.packets_received) / self.packets_sent if self.packets_sent > 0 else 0
        print(f"Packet Loss: {packet_loss:.2%}")
        avg_latency = self.total_latency / self.packets_received if self.packets_received > 0 else 0
        print(f"Average Latency: {avg_latency:.2f}s")
        if self.latencies:
            print(f"Min Latency: {min(self.latencies):.2f}s")
            print(f"Max Latency: {max(self.latencies):.2f}s")
        print("--------------------------\n")


def main():
    """Sets up and runs the network simulation."""
    env = simpy.Environment()
    stats = SimulationStats()

    # Create nodes
    node_a = Node(env, "A", stats)
    node_b = Node(env, "B", stats)
    node_c = Node(env, "C", stats)
    node_d = Node(env, "D", stats)

    # Create links and connect nodes
    link_ab = Link(env, node_a, node_b)
    link_bc = Link(env, node_b, node_c)
    link_ad = Link(env, node_a, node_d)
    link_dc = Link(env, node_d, node_c)
    node_a.add_link(link_ab, node_b)
    node_b.add_link(link_ab, node_a)
    node_b.add_link(link_bc, node_c)
    node_c.add_link(link_bc, node_b)
    node_a.add_link(link_ad, node_d)
    node_d.add_link(link_ad, node_a)
    node_d.add_link(link_dc, node_c)
    node_c.add_link(link_dc, node_d)


    # Add routes
    node_a.add_route("C", "B") # Initial route
    node_b.add_route("C", "C")
    node_d.add_route("C", "C")

    # Simulation process
    def traffic_generator(env, start_node, dest_node_name, interval=0.5):
        """Generates packets with a given interval."""
        packet_id = 0
        while True:
            yield env.timeout(random.expovariate(1.0 / interval))
            packet_id += 1
            packet = Packet(packet_id, start_node.name, dest_node_name, env.now)
            stats.record_sent()
            print(f"{env.now:.2f}: Generating packet {packet.id} at {start_node.name}")
            start_node.send_packet(packet, start_node.routing_table[dest_node_name])

    env.process(traffic_generator(env, node_a, "C"))

    def disruption(env, link, time):
        """Causes a link to fail at a specific time."""
        yield env.timeout(time)
        link.fail()

    def monitor_and_reconfigure(env, link_to_monitor, node_to_reconfigure):
        """Monitors a link and reconfigures a node if the link fails."""
        while True:
            yield env.timeout(1) # Check every 1 second
            if link_to_monitor.failed:
                print(f"{env.now:.2f}: Monitor detected link failure. Reconfiguring route at {node_to_reconfigure.name}.")
                node_to_reconfigure.add_route("C", "D") # Reroute through D
                break # Stop monitoring after reconfiguration

    env.process(disruption(env, link_bc, 2))
    env.process(monitor_and_reconfigure(env, link_bc, node_a))

    print("--- Network Simulation Starting ---")
    env.run(until=5)
    print("--- Network Simulation Finished ---")
    stats.print_summary()

if __name__ == "__main__":
    main()