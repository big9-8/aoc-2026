import argparse
from typing import Optional, Self
import logging 
import sys

sys.setrecursionlimit(10000) 

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
handler = logging.StreamHandler(sys.stdout)
logger.addHandler(handler)

class Node:
    def __init__(self, num:int):
        self.num = num
        self.connections:list[Self] = []
        self.edge_dist = -1

    def __repr__(self):
        conn_nums = ", ".join([str(n.num) for n in self.connections])
        return f"Node {self.num}. Currently connected to nodes: {conn_nums}"

    def add_connection(self, node):
        if node not in self.connections:
            self.connections.append(node)

    @property
    def is_edge(self):
        return len(self.connections) < 4

    @property
    def is_corner(self):
        return len(self.connections) == 2

    # def bread_search(self):
    #     '''find the breadge'''

    #     dist = 0
    #     found_dist = None
        
    #     # if its already an edge we're done
    #     if not self.is_edge():
    #         exclude = [self]
    #         last_checked = [self]

    #         while True: #yolo
    #             # check next onion layer of nodes
    #             dist += 1
    #             check:list[Node] = []
    #             for node in last_checked:
    #                 check.extend([n for n in node.connections if n not in exclude])
                
    #             # if there's an edge we're just done
    #             if any([node.is_edge() for node in check]):
    #                 break

    #             # otherwise prep for next layer
    #             else:
    #                 last_checked = check
    #                 exclude.extend(last_checked)

    #     self.edge_dist = dist

    def propagate_edge(self, previous_edge_dist:int):

        # if this node is further from the edge than this connection makes it (or uninitialized), it needs to be propagated
        if self.edge_dist == -1 or self.edge_dist > previous_edge_dist + 1:

            # update dist. make sure its not an uninitialized edge first
            if self.is_edge:
                self.edge_dist = 0
            else:
                self.edge_dist = previous_edge_dist + 1

            # once we have this nodes new dist, propagate it out
            for node in self.connections:
                node.propagate_edge(self.edge_dist)

class NodeMap:
    def __init__(self):
        self.nodes:dict[int, Node] = {}

    @property
    def node_nums(self) -> list[int]:
        if self.nodes:
            return list(self.nodes.keys())
        else:
            return []
        
    def add_node(self, node_num:int, connect_nums:list[int]):

        # check if we already made this node as a connection
        if node_num not in self.node_nums:
            # initialize node
            node = Node(node_num)

            # add the original FIRST SO WE DONT INFINTELY RECURSE LIKE A MORON
            self.nodes[node_num] = node

        # if we have made it just retireve that
        else:
            node = self.nodes[node_num]

        # if it came with connections, add those as Nodes
        if connect_nums:
            for conn_num in connect_nums:

                # if it's not in NodeMap yet, there isnt a node with this number yet
                if conn_num not in self.node_nums:

                    # add it with a connection back to the Node we're making
                    self.add_node(conn_num, [node_num])

                # if it is, we just need to add the connections
                else:
                    found_node = self.nodes[conn_num]
                    node.add_connection(found_node)
                    found_node.add_connection(node)

        pass

    def _explore_map(self):

        # for node in self.nodes.values():
        #     node.bread_search()

        # '''Spiral in from corner marking edge dist of each node along the way '''
        # # start from corner
        # for node in self.nodes.values():
        #     if node.is_corner:
        #         break
        
        # dist = 0
        # turns = 0
        # while True: #yolo

        #     # update dist
        #     node.edge_dist = dist

        #     # find next node to walk
        #     uninit_connections = [n for n in node.connections if n.edge_dist == -1]

        #     '''IM GOIN TO BED BRAINDUMP
        #     Walk should start from corner, follow all 4 edges, then spiral in before hitting evaluated node
        #     First node can pick either of its 2 options, then idfk im taking a bath why cant I just recurse into infinity fuck u python'''
        #     if len(uninit_connections) == 2: 
        #     for node in node.connections:

        for node in self.nodes.values():
            if node.is_edge:
                node.propagate_edge(0)
                break

    @property
    def center(self) -> Node:
        self._explore_map()
        max_dist = 0
        for node in self.nodes.values():
            if node.edge_dist > max_dist:
                max_dist = node.edge_dist
                center_candidate = node
        return center_candidate

def pt1(map:NodeMap) -> int:
    return map.center.num

def read_file(input_file:str) -> NodeMap:
    '''read input in'''
    with open(input_file) as f:
        input_lines = f.read().splitlines()

    map = NodeMap()
    for idx, line in enumerate(input_lines):
        start_node_txt, remaining_text = line.split("-")
        conn_nodes = [int(e) for e in remaining_text.split(",")]

        logger.debug("Making line " + str(idx) + " node(s) from file: " + line)
        map.add_node(int(start_node_txt), conn_nodes)

    return map

def get_args(args:Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(dest = 'input_lines')
    if args:
        return parser.parse_args(args)
    else:
        return parser.parse_args()

if __name__ == "__main__":
    args = get_args()
    map = read_file(args.input_lines)
    ans1 = pt1(map)
    print(ans1)