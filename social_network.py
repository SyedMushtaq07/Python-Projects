from collections import deque, defaultdict
import random

class SocialNetwork:
    def __init__(self):
        self.users = {}
        self.friendships = defaultdict(set)
    
    def add_user(self, user_id, name, interests=None):
        """Add a user to the network"""
        if user_id in self.users:
            return False
        self.users[user_id] = {
            "name": name,
            "interests": interests or []
        }
        return True
    
    def remove_user(self, user_id):
        """Remove a user from the network"""
        if user_id not in self.users:
            return False
        
        for friend in self.friendships[user_id]:
            self.friendships[friend].discard(user_id)
        
        del self.friendships[user_id]
        del self.users[user_id]
        return True
    
    def add_friendship(self, user1, user2):
        """Create friendship between two users"""
        if user1 not in self.users or user2 not in self.users or user1 == user2:
            return False
        
        self.friendships[user1].add(user2)
        self.friendships[user2].add(user1)
        return True
    
    def remove_friendship(self, user1, user2):
        """Remove friendship between two users"""
        if user1 not in self.users or user2 not in self.users:
            return False
        
        self.friendships[user1].discard(user2)
        self.friendships[user2].discard(user1)
        return True
    
    def get_friends(self, user_id):
        """Get list of friends for a user"""
        if user_id not in self.users:
            return []
        return list(self.friendships[user_id])
    
    def get_mutual_friends(self, user1, user2):
        """Find mutual friends between two users"""
        if user1 not in self.users or user2 not in self.users:
            return []
        return list(self.friendships[user1] & self.friendships[user2])
    
    def shortest_path(self, user1, user2):
        """Find shortest path between two users using BFS"""
        if user1 not in self.users or user2 not in self.users:
            return []
        
        if user1 == user2:
            return [user1]
        
        queue = deque([(user1, [user1])])
        visited = {user1}
        
        while queue:
            current, path = queue.popleft()
            
            for friend in self.friendships[current]:
                if friend == user2:
                    return path + [friend]
                
                if friend not in visited:
                    visited.add(friend)
                    queue.append((friend, path + [friend]))
        
        return []
    
    def degrees_of_separation(self, user1, user2):
        """Calculate degrees of separation between two users"""
        path = self.shortest_path(user1, user2)
        return len(path) - 1 if path else -1
    
    def friend_suggestions(self, user_id, top_k=5):
        """Suggest friends based on mutual friends and interests"""
        if user_id not in self.users:
            return []
        
        friends = self.friendships[user_id]
        suggestions = defaultdict(int)
        user_interests = set(self.users[user_id]["interests"])
        
        # Score based on mutual friends
        for friend in friends:
            for friend_of_friend in self.friendships[friend]:
                if friend_of_friend != user_id and friend_of_friend not in friends:
                    suggestions[friend_of_friend] += 1
        
        # Boost score based on common interests
        for candidate in suggestions:
            candidate_interests = set(self.users[candidate]["interests"])
            common_interests = len(user_interests & candidate_interests)
            suggestions[candidate] += common_interests * 2
        
        # Sort by score
        ranked = sorted(suggestions.items(), key=lambda x: x[1], reverse=True)
        return [(user, score) for user, score in ranked[:top_k]]
    
    def get_network_stats(self):
        """Get network statistics"""
        if not self.users:
            return {}
        
        total_friendships = sum(len(friends) for friends in self.friendships.values()) // 2
        avg_friends = sum(len(friends) for friends in self.friendships.values()) / len(self.users)
        
        return {
            "total_users": len(self.users),
            "total_friendships": total_friendships,
            "avg_friends": avg_friends
        }
    
    def find_influencers(self, top_k=5):
        """Find most connected users (influencers)"""
        influence_scores = [(user_id, len(self.friendships[user_id])) 
                           for user_id in self.users]
        influence_scores.sort(key=lambda x: x[1], reverse=True)
        return influence_scores[:top_k]
    
    def find_communities(self):
        """Find connected components (communities) using DFS"""
        visited = set()
        communities = []
        
        def dfs(user, community):
            visited.add(user)
            community.append(user)
            for friend in self.friendships[user]:
                if friend not in visited:
                    dfs(friend, community)
        
        for user in self.users:
            if user not in visited:
                community = []
                dfs(user, community)
                communities.append(community)
        
        return communities
    
    def get_friends_of_friends(self, user_id):
        """Get all friends of friends (2nd degree connections)"""
        if user_id not in self.users:
            return []
        
        friends = self.friendships[user_id]
        friends_of_friends = set()
        
        for friend in friends:
            friends_of_friends.update(self.friendships[friend])
        
        friends_of_friends.discard(user_id)
        friends_of_friends -= friends
        
        return list(friends_of_friends)
    
    def visualize_network(self, user_id=None, depth=1):
        """Simple text visualization of network"""
        if user_id:
            if user_id not in self.users:
                return []
            
            lines = [f"{self.users[user_id]['name']} ({user_id})"]
            visited = {user_id}
            queue = deque([(user_id, 0)])
            
            while queue:
                current, level = queue.popleft()
                if level >= depth:
                    continue
                
                for friend in sorted(self.friendships[current]):
                    if friend not in visited:
                        visited.add(friend)
                        indent = "  " * (level + 1)
                        lines.append(f"{indent}└─ {self.users[friend]['name']} ({friend})")
                        queue.append((friend, level + 1))
            
            return lines
        else:
            lines = ["Network Overview:"]
            for user_id in sorted(self.users.keys()):
                friend_count = len(self.friendships[user_id])
                lines.append(f"  {self.users[user_id]['name']} ({user_id}): {friend_count} friends")
            return lines

def load_sample_data(network):
    """Load sample social network data"""
    users = [
        ("u1", "Alice", ["coding", "music", "travel"]),
        ("u2", "Bob", ["coding", "gaming", "sports"]),
        ("u3", "Charlie", ["music", "art", "travel"]),
        ("u4", "Diana", ["coding", "reading", "music"]),
        ("u5", "Eve", ["gaming", "sports", "cooking"]),
        ("u6", "Frank", ["travel", "photography", "art"]),
        ("u7", "Grace", ["coding", "music", "reading"]),
        ("u8", "Henry", ["sports", "gaming", "fitness"]),
    ]
    
    for user_id, name, interests in users:
        network.add_user(user_id, name, interests)
    
    friendships = [
        ("u1", "u2"), ("u1", "u3"), ("u1", "u4"),
        ("u2", "u4"), ("u2", "u5"),
        ("u3", "u4"), ("u3", "u6"),
        ("u4", "u7"),
        ("u5", "u8"),
        ("u6", "u7"),
    ]
    
    for user1, user2 in friendships:
        network.add_friendship(user1, user2)

def demo():
    print("="*60)
    print("SOCIAL NETWORK DEMO")
    print("="*60 + "\n")
    
    network = SocialNetwork()
    load_sample_data(network)
    
    stats = network.get_network_stats()
    print(f"Network Stats:")
    print(f"  Users: {stats['total_users']}")
    print(f"  Friendships: {stats['total_friendships']}")
    print(f"  Avg Friends: {stats['avg_friends']:.2f}\n")
    
    print("1. Friend Suggestions for Alice (u1):")
    print("-" * 60)
    suggestions = network.friend_suggestions("u1", top_k=3)
    for user_id, score in suggestions:
        user = network.users[user_id]
        print(f"  {user['name']} ({user_id}) - Score: {score}")
    print()
    
    print("2. Shortest Path (Alice to Henry):")
    print("-" * 60)
    path = network.shortest_path("u1", "u8")
    if path:
        path_names = [network.users[uid]["name"] for uid in path]
        print(f"  {' → '.join(path_names)}")
        print(f"  Degrees of separation: {len(path) - 1}")
    print()
    
    print("3. Mutual Friends (Alice & Charlie):")
    print("-" * 60)
    mutual = network.get_mutual_friends("u1", "u3")
    for user_id in mutual:
        print(f"  {network.users[user_id]['name']} ({user_id})")
    print()
    
    print("4. Top Influencers:")
    print("-" * 60)
    influencers = network.find_influencers(top_k=3)
    for user_id, friend_count in influencers:
        print(f"  {network.users[user_id]['name']} ({user_id}): {friend_count} friends")
    print()
    
    print("5. Network Visualization (Alice's network):")
    print("-" * 60)
    for line in network.visualize_network("u1", depth=2):
        print(f"  {line}")
    
    print("\n" + "="*60)

def interactive():
    print("\n" + "="*60)
    print("INTERACTIVE SOCIAL NETWORK")
    print("="*60)
    print("\nCommands:")
    print("  add <id> <name> [interests]     - Add user")
    print("  remove <id>                     - Remove user")
    print("  friend <id1> <id2>              - Add friendship")
    print("  unfriend <id1> <id2>            - Remove friendship")
    print("  friends <id>                    - Show friends")
    print("  suggest <id>                    - Friend suggestions")
    print("  path <id1> <id2>                - Shortest path")
    print("  mutual <id1> <id2>              - Mutual friends")
    print("  influencers                     - Top influencers")
    print("  communities                     - Find communities")
    print("  visualize [id]                  - Visualize network")
    print("  stats                           - Network statistics")
    print("  list                            - List all users")
    print("  demo                            - Run demo")
    print("  exit                            - Quit")
    print("\n" + "="*60 + "\n")
    
    network = SocialNetwork()
    load_sample_data(network)
    print("✓ Loaded 8 sample users\n")
    
    while True:
        try:
            user_input = input(">>> ").strip()
            if not user_input:
                continue
            
            parts = user_input.split()
            cmd = parts[0]
            
            if cmd == "exit":
                break
            
            elif cmd == "add" and len(parts) >= 3:
                user_id, name = parts[1], parts[2]
                interests = parts[3].split(",") if len(parts) > 3 else []
                if network.add_user(user_id, name, interests):
                    print(f"✓ Added user {name} ({user_id})")
                else:
                    print(f"User {user_id} already exists")
            
            elif cmd == "remove" and len(parts) == 2:
                if network.remove_user(parts[1]):
                    print(f"✓ Removed user {parts[1]}")
                else:
                    print(f"User {parts[1]} not found")
            
            elif cmd == "friend" and len(parts) == 3:
                if network.add_friendship(parts[1], parts[2]):
                    print(f"✓ {parts[1]} and {parts[2]} are now friends")
                else:
                    print("Failed to add friendship")
            
            elif cmd == "unfriend" and len(parts) == 3:
                if network.remove_friendship(parts[1], parts[2]):
                    print(f"✓ Removed friendship")
                else:
                    print("Failed to remove friendship")
            
            elif cmd == "friends" and len(parts) == 2:
                friends = network.get_friends(parts[1])
                print(f"\nFriends of {parts[1]}:")
                for friend_id in friends:
                    print(f"  {network.users[friend_id]['name']} ({friend_id})")
            
            elif cmd == "suggest" and len(parts) == 2:
                suggestions = network.friend_suggestions(parts[1], top_k=5)
                print(f"\nFriend suggestions for {parts[1]}:")
                for user_id, score in suggestions:
                    print(f"  {network.users[user_id]['name']} ({user_id}) - Score: {score}")
            
            elif cmd == "path" and len(parts) == 3:
                path = network.shortest_path(parts[1], parts[2])
                if path:
                    names = [network.users[uid]["name"] for uid in path]
                    print(f"\nPath: {' → '.join(names)}")
                    print(f"Degrees: {len(path) - 1}")
                else:
                    print("No path found")
            
            elif cmd == "mutual" and len(parts) == 3:
                mutual = network.get_mutual_friends(parts[1], parts[2])
                print(f"\nMutual friends:")
                for user_id in mutual:
                    print(f"  {network.users[user_id]['name']} ({user_id})")
            
            elif cmd == "influencers":
                influencers = network.find_influencers(top_k=5)
                print("\nTop Influencers:")
                for user_id, count in influencers:
                    print(f"  {network.users[user_id]['name']} ({user_id}): {count} friends")
            
            elif cmd == "communities":
                communities = network.find_communities()
                print(f"\nFound {len(communities)} communities:")
                for i, community in enumerate(communities, 1):
                    names = [network.users[uid]["name"] for uid in community]
                    print(f"  Community {i}: {', '.join(names)}")
            
            elif cmd == "visualize":
                user_id = parts[1] if len(parts) > 1 else None
                for line in network.visualize_network(user_id, depth=2):
                    print(line)
            
            elif cmd == "stats":
                stats = network.get_network_stats()
                print("\nNetwork Statistics:")
                print(f"  Total users: {stats['total_users']}")
                print(f"  Total friendships: {stats['total_friendships']}")
                print(f"  Avg friends per user: {stats['avg_friends']:.2f}")
            
            elif cmd == "list":
                print("\nAll Users:")
                for user_id in sorted(network.users.keys()):
                    user = network.users[user_id]
                    friend_count = len(network.friendships[user_id])
                    print(f"  {user['name']} ({user_id}): {friend_count} friends")
            
            elif cmd == "demo":
                demo()
            
            else:
                print("Invalid command")
        
        except (KeyboardInterrupt, EOFError):
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("\nGoodbye!")

if __name__ == "__main__":
    print("\nSocial Network Friend Graph")
    print("1. Demo")
    print("2. Interactive")
    print("3. Exit")
    
    while True:
        try:
            choice = input("\nChoice (1-3): ").strip()
            
            if choice == "1":
                demo()
            elif choice == "2":
                interactive()
            elif choice == "3":
                print("\nGoodbye!")
                break
            else:
                print("Invalid choice")
        
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break
