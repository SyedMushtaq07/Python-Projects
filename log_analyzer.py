import re
from collections import defaultdict, Counter
from datetime import datetime

class LogAnalyzer:
    def __init__(self):
        self.logs = []
        self.patterns = {
            "apache": r'(\S+) \S+ \S+ \[(.*?)\] "(\S+) (\S+) \S+" (\d+) (\d+)',
            "nginx": r'(\S+) - - \[(.*?)\] "(\S+) (\S+) \S+" (\d+) (\d+)',
            "syslog": r'(\w+\s+\d+\s+\d+:\d+:\d+) (\S+) (\S+): (.*)',
            "json": r'\{.*\}',
            "error": r'(ERROR|FATAL|CRITICAL)',
            "warning": r'(WARN|WARNING)',
            "info": r'(INFO|DEBUG|TRACE)'
        }
    
    def parse_log(self, log_line, log_type="auto"):
        """Parse a log line based on type"""
        log_line = log_line.strip()
        
        if log_type == "auto":
            log_type = self._detect_type(log_line)
        
        parsed = {
            "raw": log_line,
            "type": log_type,
            "timestamp": None,
            "level": self._extract_level(log_line),
            "ip": None,
            "method": None,
            "path": None,
            "status": None,
            "size": None,
            "message": None
        }
        
        if log_type == "apache" or log_type == "nginx":
            match = re.search(self.patterns[log_type], log_line)
            if match:
                parsed["ip"] = match.group(1)
                parsed["timestamp"] = match.group(2)
                parsed["method"] = match.group(3)
                parsed["path"] = match.group(4)
                parsed["status"] = int(match.group(5))
                parsed["size"] = int(match.group(6))
        
        elif log_type == "syslog":
            match = re.search(self.patterns[log_type], log_line)
            if match:
                parsed["timestamp"] = match.group(1)
                parsed["ip"] = match.group(2)
                parsed["message"] = match.group(4)
        
        return parsed
    
    def _detect_type(self, log_line):
        """Auto-detect log type"""
        if re.search(r'"GET|POST|PUT|DELETE', log_line):
            if " - - [" in log_line:
                return "nginx"
            return "apache"
        elif re.search(r'\w+\s+\d+\s+\d+:\d+:\d+', log_line):
            return "syslog"
        return "generic"
    
    def _extract_level(self, log_line):
        """Extract log level"""
        if re.search(self.patterns["error"], log_line, re.IGNORECASE):
            return "ERROR"
        elif re.search(self.patterns["warning"], log_line, re.IGNORECASE):
            return "WARNING"
        elif re.search(self.patterns["info"], log_line, re.IGNORECASE):
            return "INFO"
        return "UNKNOWN"
    
    def add_log(self, log_line, log_type="auto"):
        """Add a log entry"""
        parsed = self.parse_log(log_line, log_type)
        self.logs.append(parsed)
    
    def add_logs_bulk(self, log_lines, log_type="auto"):
        """Add multiple log entries"""
        for line in log_lines:
            if line.strip():
                self.add_log(line, log_type)
    
    def filter_by_level(self, level):
        """Filter logs by level"""
        return [log for log in self.logs if log["level"] == level]
    
    def filter_by_status(self, status_code):
        """Filter logs by HTTP status code"""
        return [log for log in self.logs if log["status"] == status_code]
    
    def filter_by_ip(self, ip_address):
        """Filter logs by IP address"""
        return [log for log in self.logs if log["ip"] == ip_address]
    
    def filter_by_pattern(self, pattern):
        """Filter logs by regex pattern"""
        regex = re.compile(pattern, re.IGNORECASE)
        return [log for log in self.logs if regex.search(log["raw"])]
    
    def get_statistics(self):
        """Get overall statistics"""
        if not self.logs:
            return {}
        
        stats = {
            "total_logs": len(self.logs),
            "by_level": Counter(log["level"] for log in self.logs),
            "by_type": Counter(log["type"] for log in self.logs),
            "by_status": Counter(log["status"] for log in self.logs if log["status"]),
            "unique_ips": len(set(log["ip"] for log in self.logs if log["ip"])),
            "total_bytes": sum(log["size"] for log in self.logs if log["size"])
        }
        
        return stats
    
    def get_top_ips(self, top_k=10):
        """Get most frequent IP addresses"""
        ip_counts = Counter(log["ip"] for log in self.logs if log["ip"])
        return ip_counts.most_common(top_k)
    
    def get_top_paths(self, top_k=10):
        """Get most requested paths"""
        path_counts = Counter(log["path"] for log in self.logs if log["path"])
        return path_counts.most_common(top_k)
    
    def get_error_rate(self):
        """Calculate error rate (4xx and 5xx responses)"""
        total = len([log for log in self.logs if log["status"]])
        if total == 0:
            return 0.0
        
        errors = len([log for log in self.logs 
                     if log["status"] and log["status"] >= 400])
        return (errors / total) * 100
    
    def detect_anomalies(self, threshold=10):
        """Detect potential anomalies (high frequency from single IP)"""
        ip_counts = Counter(log["ip"] for log in self.logs if log["ip"])
        anomalies = [(ip, count) for ip, count in ip_counts.items() 
                    if count > threshold]
        return sorted(anomalies, key=lambda x: x[1], reverse=True)
    
    def get_time_distribution(self):
        """Get distribution of logs over time (by hour)"""
        hour_counts = defaultdict(int)
        
        for log in self.logs:
            if log["timestamp"]:
                try:
                    # Try to extract hour from timestamp
                    hour_match = re.search(r'(\d+):(\d+):(\d+)', log["timestamp"])
                    if hour_match:
                        hour = int(hour_match.group(1))
                        hour_counts[hour] += 1
                except:
                    pass
        
        return dict(sorted(hour_counts.items()))
    
    def search(self, query):
        """Search logs by keyword"""
        query_lower = query.lower()
        return [log for log in self.logs if query_lower in log["raw"].lower()]
    
    def get_status_distribution(self):
        """Get HTTP status code distribution"""
        status_groups = {
            "2xx": 0,
            "3xx": 0,
            "4xx": 0,
            "5xx": 0
        }
        
        for log in self.logs:
            if log["status"]:
                if 200 <= log["status"] < 300:
                    status_groups["2xx"] += 1
                elif 300 <= log["status"] < 400:
                    status_groups["3xx"] += 1
                elif 400 <= log["status"] < 500:
                    status_groups["4xx"] += 1
                elif 500 <= log["status"] < 600:
                    status_groups["5xx"] += 1
        
        return status_groups
    
    def clear(self):
        """Clear all logs"""
        self.logs = []

def generate_sample_logs():
    """Generate sample log data"""
    logs = [
        '192.168.1.1 - - [10/Oct/2023:13:55:36] "GET /index.html HTTP/1.1" 200 2326',
        '192.168.1.2 - - [10/Oct/2023:13:56:12] "POST /api/login HTTP/1.1" 200 512',
        '192.168.1.1 - - [10/Oct/2023:13:57:45] "GET /about.html HTTP/1.1" 200 1543',
        '192.168.1.3 - - [10/Oct/2023:14:01:23] "GET /products HTTP/1.1" 404 234',
        '192.168.1.2 - - [10/Oct/2023:14:05:11] "POST /api/data HTTP/1.1" 500 128',
        '192.168.1.4 - - [10/Oct/2023:14:10:33] "GET /contact HTTP/1.1" 200 987',
        '192.168.1.1 - - [10/Oct/2023:14:15:22] "GET /admin HTTP/1.1" 403 156',
        '192.168.1.5 - - [10/Oct/2023:14:20:45] "GET /index.html HTTP/1.1" 200 2326',
        '192.168.1.3 - - [10/Oct/2023:14:25:11] "POST /api/submit HTTP/1.1" 201 64',
        '192.168.1.1 - - [10/Oct/2023:14:30:56] "GET /dashboard HTTP/1.1" 200 4521',
        '192.168.1.1 - - [10/Oct/2023:14:35:12] "GET /profile HTTP/1.1" 200 1234',
        '192.168.1.6 - - [10/Oct/2023:14:40:33] "GET /api/users HTTP/1.1" 500 89',
        '192.168.1.2 - - [10/Oct/2023:14:45:21] "DELETE /api/user/123 HTTP/1.1" 204 0',
        '192.168.1.7 - - [10/Oct/2023:14:50:44] "GET /search?q=test HTTP/1.1" 200 3421',
        '192.168.1.1 - - [10/Oct/2023:14:55:09] "GET /logout HTTP/1.1" 302 0',
    ]
    return logs

def demo():
    print("="*60)
    print("LOG ANALYZER DEMO")
    print("="*60 + "\n")
    
    analyzer = LogAnalyzer()
    logs = generate_sample_logs()
    analyzer.add_logs_bulk(logs)
    
    print(f"Loaded {len(logs)} log entries\n")
    
    print("1. Overall Statistics:")
    print("-" * 60)
    stats = analyzer.get_statistics()
    print(f"  Total logs: {stats['total_logs']}")
    print(f"  Unique IPs: {stats['unique_ips']}")
    print(f"  Total bytes: {stats['total_bytes']}")
    print(f"  Error rate: {analyzer.get_error_rate():.2f}%\n")
    
    print("2. Status Code Distribution:")
    print("-" * 60)
    status_dist = analyzer.get_status_distribution()
    for status, count in status_dist.items():
        if count > 0:
            print(f"  {status}: {count}")
    print()
    
    print("3. Top IP Addresses:")
    print("-" * 60)
    top_ips = analyzer.get_top_ips(top_k=5)
    for ip, count in top_ips:
        print(f"  {ip}: {count} requests")
    print()
    
    print("4. Top Requested Paths:")
    print("-" * 60)
    top_paths = analyzer.get_top_paths(top_k=5)
    for path, count in top_paths:
        print(f"  {path}: {count} requests")
    print()
    
    print("5. Anomaly Detection (threshold=3):")
    print("-" * 60)
    anomalies = analyzer.detect_anomalies(threshold=3)
    for ip, count in anomalies:
        print(f"  {ip}: {count} requests (potential anomaly)")
    print()
    
    print("6. Error Logs:")
    print("-" * 60)
    errors = [log for log in analyzer.logs if log["status"] and log["status"] >= 400]
    for log in errors[:5]:
        print(f"  {log['ip']} - {log['method']} {log['path']} - {log['status']}")
    
    print("\n" + "="*60)

def interactive():
    print("\n" + "="*60)
    print("INTERACTIVE LOG ANALYZER")
    print("="*60)
    print("\nCommands:")
    print("  load                    - Load sample logs")
    print("  add <log_line>          - Add log entry")
    print("  stats                   - Show statistics")
    print("  filter level <level>    - Filter by level")
    print("  filter status <code>    - Filter by status code")
    print("  filter ip <address>     - Filter by IP")
    print("  search <query>          - Search logs")
    print("  top ips [n]             - Top IP addresses")
    print("  top paths [n]           - Top paths")
    print("  errors                  - Show error logs")
    print("  anomalies [threshold]   - Detect anomalies")
    print("  distribution            - Status distribution")
    print("  clear                   - Clear all logs")
    print("  demo                    - Run demo")
    print("  exit                    - Quit")
    print("\n" + "="*60 + "\n")
    
    analyzer = LogAnalyzer()
    
    while True:
        try:
            user_input = input(">>> ").strip()
            if not user_input:
                continue
            
            parts = user_input.split(None, 2)
            cmd = parts[0]
            
            if cmd == "exit":
                break
            
            elif cmd == "load":
                logs = generate_sample_logs()
                analyzer.add_logs_bulk(logs)
                print(f"✓ Loaded {len(logs)} sample logs")
            
            elif cmd == "add" and len(parts) >= 2:
                log_line = parts[1] if len(parts) == 2 else user_input[4:]
                analyzer.add_log(log_line)
                print("✓ Added log entry")
            
            elif cmd == "stats":
                stats = analyzer.get_statistics()
                print("\nStatistics:")
                print(f"  Total logs: {stats['total_logs']}")
                print(f"  Unique IPs: {stats['unique_ips']}")
                print(f"  Total bytes: {stats['total_bytes']}")
                print(f"  Error rate: {analyzer.get_error_rate():.2f}%")
            
            elif cmd == "filter" and len(parts) >= 3:
                filter_type = parts[1]
                value = parts[2]
                
                if filter_type == "level":
                    results = analyzer.filter_by_level(value.upper())
                elif filter_type == "status":
                    results = analyzer.filter_by_status(int(value))
                elif filter_type == "ip":
                    results = analyzer.filter_by_ip(value)
                else:
                    print("Unknown filter type")
                    continue
                
                print(f"\nFound {len(results)} results:")
                for log in results[:10]:
                    print(f"  {log['raw'][:80]}")
            
            elif cmd == "search" and len(parts) >= 2:
                query = parts[1]
                results = analyzer.search(query)
                print(f"\nFound {len(results)} results:")
                for log in results[:10]:
                    print(f"  {log['raw'][:80]}")
            
            elif cmd == "top" and len(parts) >= 2:
                top_type = parts[1]
                n = int(parts[2]) if len(parts) > 2 else 10
                
                if top_type == "ips":
                    results = analyzer.get_top_ips(n)
                    print(f"\nTop {n} IP Addresses:")
                    for ip, count in results:
                        print(f"  {ip}: {count} requests")
                
                elif top_type == "paths":
                    results = analyzer.get_top_paths(n)
                    print(f"\nTop {n} Paths:")
                    for path, count in results:
                        print(f"  {path}: {count} requests")
            
            elif cmd == "errors":
                errors = [log for log in analyzer.logs 
                         if log["status"] and log["status"] >= 400]
                print(f"\nError Logs ({len(errors)}):")
                for log in errors[:20]:
                    print(f"  {log['ip']} - {log['method']} {log['path']} - {log['status']}")
            
            elif cmd == "anomalies":
                threshold = int(parts[1]) if len(parts) > 1 else 10
                anomalies = analyzer.detect_anomalies(threshold)
                print(f"\nAnomalies (threshold={threshold}):")
                for ip, count in anomalies:
                    print(f"  {ip}: {count} requests")
            
            elif cmd == "distribution":
                dist = analyzer.get_status_distribution()
                print("\nStatus Code Distribution:")
                for status, count in dist.items():
                    if count > 0:
                        print(f"  {status}: {count}")
            
            elif cmd == "clear":
                analyzer.clear()
                print("✓ Cleared all logs")
            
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
    print("\nLog Analyzer")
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
