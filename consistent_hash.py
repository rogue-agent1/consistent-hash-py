import hashlib, bisect
class ConsistentHash:
    def __init__(s, nodes=None, replicas=100):
        s.replicas=replicas;s.ring=[];s.node_map={};s.nodes=set()
        if nodes:
            for n in nodes: s.add_node(n)
    def _hash(s, key): return int(hashlib.md5(key.encode()).hexdigest(), 16)
    def add_node(s, node):
        s.nodes.add(node)
        for i in range(s.replicas):
            h=s._hash(f"{node}:{i}");bisect.insort(s.ring, h);s.node_map[h]=node
    def remove_node(s, node):
        s.nodes.discard(node)
        for i in range(s.replicas):
            h=s._hash(f"{node}:{i}");s.ring.remove(h);del s.node_map[h]
    def get_node(s, key):
        if not s.ring: return None
        h=s._hash(key);idx=bisect.bisect_right(s.ring, h)%len(s.ring)
        return s.node_map[s.ring[idx]]
def demo():
    ch=ConsistentHash(["server1","server2","server3"], replicas=50)
    dist={n:0 for n in ch.nodes}
    for i in range(1000): dist[ch.get_node(f"key_{i}")]+=1
    print("Distribution:")
    for n,c in sorted(dist.items()): print(f"  {n}: {c} keys")
    ch.remove_node("server2")
    moved=sum(1 for i in range(1000) if ch.get_node(f"key_{i}")!=list(dist.keys())[0])
    print(f"After removing server2: ~{moved} keys moved")
if __name__ == "__main__": demo()
