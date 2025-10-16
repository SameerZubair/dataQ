import simpy
import random

class Packet:
    """A single packet in the network."""
    def __init__(self, packet_id, source, destination, creation_time):
        self.id = packet_id
        self.source = source
        self.destination = destination
        self.creation_time = creation_time
        self.path = []

class Node:
    """A node in the network."""
    def __init__(self, env, name, stats):
        self.env = env
        self.name = name
        self.stats = stats
        self.ports = {}
        self.routing_table = {}
        self.packet_queue = simpy.Store(env)
        self.env.process(self.packet_processor())

    def add_link(self, link, to_node):
        """Adds a link to another node."""
        self.ports[to_node.name] = link

    def add_route(self, destination, next_hop):
        """Adds a static route to the node's routing table."""
        self.routing_table[destination] = next_hop

    def receive_packet(self, packet):
        """Receives a packet and puts it in the queue."""
        packet.path.append(self.name)
        print(f"{self.env.now:.2f}: {self.name} received packet {packet.id}")
        self.packet_queue.put(packet)

    def packet_processor(self):
        """Processes packets from the queue."""
        while True:
            packet = yield self.packet_queue.get()
            if packet.destination == self.name:
                self.stats.record_received(packet, self.env.now)
            else:
                next_hop = self.routing_table.get(packet.destination)
                if next_hop:
                    self.send_packet(packet, next_hop)
                else:
                    print(f"{self.env.now:.2f}: {self.name} has no route to {packet.destination}. Packet {packet.id} dropped.")

    def send_packet(self, packet, destination_node_name):
        """Sends a packet to a destination node."""
        if destination_node_name in self.ports:
            link = self.ports[destination_node_name]
            print(f"{self.env.now:.2f}: {self.name} sending packet {packet.id} to {destination_node_name}")
            self.env.process(link.transport_packet(packet, self))
        else:
            print(f"{self.env.now:.2f}: {self.name} has no link to {destination_node_name}")

class Link:
    """A link between two nodes."""
    def __init__(self, env, node1, node2, latency=0.05, bandwidth=100):
        self.env = env
        self.node1 = node1
        self.node2 = node2
        self.latency = latency
        self.bandwidth = bandwidth
        self.resource = simpy.Resource(env, capacity=1) # Simulates bandwidth
        self.failed = False

    def transport_packet(self, packet, sending_node):
        """Transports a packet from one node to another."""
        if not self.failed:
            with self.resource.request() as req:
                yield req
                yield self.env.timeout(self.latency)
                receiving_node = self.node2 if sending_node == self.node1 else self.node1
                receiving_node.receive_packet(packet)
        else:
            print(f"{self.env.now:.2f}: Link between {self.node1.name} and {self.node2.name} is down. Packet {packet.id} dropped.")

    def fail(self):
        """Marks the link as failed."""
        self.failed = True
        print(f"{self.env.now:.2f}: Link between {self.node1.name} and {self.node2.name} has failed.")

    def recover(self):
        """Recovers the link from failure."""
        self.failed = False
        print(f"{self.env.now:.2f}: Link between {self.node1.name} and {self.node2.name} has recovered.")