# main.py - Main entry point with all features
#!/usr/bin/env python3
from agentic_ai import AgenticAI
from model_manager import model_manager
import readline
import sys

# Command completion
COMMANDS = [
    'help', 'status', 'exit', 'clear',
    'scan network', 'scan ports', 'scan quick',
    'setup server', 'setup server live',
    'create project', 'goto', 'save path', 'paths',
    'open telegram', 'send message', 'scroll',
    'learn', 'recall', 'search',
    'schedule', 'tasks',
    'generate code', 'analyze',
    'cd', 'ls', 'pwd', 'install'
]

def completer(text, state):
    options = [cmd for cmd in COMMANDS if cmd.startswith(text)]
    if state < len(options):
        return options[state]
    return None

readline.parse_and_bind("tab: complete")
readline.set_completer(completer)

def print_banner():
    banner = """
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║     ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗                     ║
║     ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝                     ║
║     ██║███████║██████╔╝██║   ██║██║███████╗                     ║
║     ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║                     ║
║     ██║██║  ██║██║  ██║ ╚████╔╝ ██║███████║                     ║
║     ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝                     ║
║                                                                   ║
║         🧠 MULTI-MODEL AGENTIC AI ASSISTANT                      ║
║                                                                   ║
║  Models Available:                                               ║
║    • Qwen2.5 Coder 1.5B - Code & Actions                        ║
║    • Qwen2.5 Instruct 1.5B - Chat & Conversation                ║
║    • OpenReasoning 1.5B - Complex Reasoning                     ║
║    • SmolLM2 1.7B - Fast Responses                              ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
    """
    print(banner)

def main():
    print_banner()
    
    agent = AgenticAI()
    
    print("📋 Type 'help' for commands, 'status' for system info\n")
    
    while True:
        try:
            user_input = input("┌─[Jarvis]\n└──╼ $ ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'exit':
                print("🤖 Shutting down... Goodbye!")
                break
            
            if user_input.lower() == 'clear':
                import os
                os.system('clear')
                print_banner()
                continue
            
            # Parse command
            lower = user_input.lower()
            
            # Help
            if lower == 'help':
                print("""
╔═══════════════════════════════════════════════════════════════╗
║                         COMMANDS                              ║
╠═══════════════════════════════════════════════════════════════╣
║ NETWORK & SYSTEM:                                             ║
║   scan network        - Full network scan                    ║
║   scan quick          - Quick ping scan                      ║
║   scan ports          - Port scan on network                 ║
║   setup server        - Start web server                     ║
║   setup server live   - Live reload server                   ║
║   status              - System status                        ║
║                                                               ║
║ PROJECTS & FILES:                                             ║
║   create project [name] [type] - Create project              ║
║   save path [name]    - Save current location                ║
║   goto [name/path]    - Navigate                             ║
║   paths               - List saved paths                     ║
║   cd [path]           - Change directory                     ║
║   ls                  - List files                           ║
║   pwd                 - Show current path                    ║
║                                                               ║
║ ANDROID AUTOMATION:                                           ║
║   open telegram       - Open Telegram                        ║
║   open telegram [group] - Open specific group                ║
║   send message to [group] [text] - Send message              ║
║   scroll [times]      - Scroll screen                        ║
║                                                               ║
║ AI FEATURES:                                                  ║
║   generate code [desc] - Generate code                      ║
║   analyze [data]      - Analyze data with AI                 ║
║   learn [topic] [info] - Teach Jarvis                        ║
║   recall [topic]      - Recall knowledge                     ║
║   search [query]      - Search knowledge                     ║
║                                                               ║
║ TASK SCHEDULING:                                              ║
║   schedule [cmd] in [sec] - Schedule task                    ║
║   tasks               - List scheduled tasks                 ║
║                                                               ║
║ ANY OTHER COMMAND will be executed in shell                  ║
╚═══════════════════════════════════════════════════════════════╝
                """)
                continue
            
            # Network commands
            elif lower == "scan network":
                result = agent.smart_scan(scan_type="full")
            elif lower == "scan quick":
                result = agent.smart_scan(scan_type="quick")
            elif lower == "scan ports":
                result = agent.smart_scan(scan_type="ports")
            
            # Server commands
            elif lower == "setup server":
                result = agent.setup_server()
            elif lower.startswith("setup server on port "):
                port = int(user_input.split()[-1])
                result = agent.setup_server(port)
            elif lower == "setup server live":
                result = agent.setup_server(server_type="live")
            
            # Project commands
            elif lower.startswith("create project "):
                parts = user_input.split()
                if len(parts) >= 3:
                    name = parts[2]
                    ptype = parts[3] if len(parts) > 3 else "web"
                    result = agent.create_project(name, ptype)
                else:
                    result = "Usage: create project [name] [type: web|python|react|flask]"
            
            # Path commands
            elif lower.startswith("save path "):
                parts = user_input.split(maxsplit=2)
                if len(parts) >= 2:
                    name = parts[1]
                    path = parts[2] if len(parts) > 2 else None
                    result = agent.save_path(name, path)
                else:
                    result = "Usage: save path [name] [optional: path]"
            
            elif lower.startswith("goto "):
                target = user_input[5:].strip()
                result = agent.goto(target)
            
            elif lower == "paths":
                result = agent.list_paths()
            
            # Android automation
            elif lower == "open telegram":
                result = agent.automate_telegram("open")
            elif lower.startswith("open telegram "):
                group = user_input[14:].strip()
                result = agent.automate_telegram("open_group", target=group)
            elif lower.startswith("send message to "):
                # Parse: send message to group message
                parts = user_input.split(maxsplit=4)
                if len(parts) >= 4:
                    group = parts[3]
                    message = parts[4] if len(parts) > 4 else ""
                    result = agent.automate_telegram("send", target=group, message=message)
                else:
                    result = "Usage: send message to [group] [message]"
            elif lower.startswith("scroll"):
                times = int(user_input.split()[1]) if len(user_input.split()) > 1 else 5
                result = agent.automate_telegram("scroll", target=times)
            
            # AI features
            elif lower.startswith("generate code "):
                description = user_input[14:].strip()
                result = agent.generate_code(description)
            elif lower.startswith("analyze "):
                data = user_input[8:].strip()
                result = agent.analyze_data(data)
            elif lower.startswith("learn "):
                parts = user_input.split(maxsplit=2)
                if len(parts) >= 3:
                    topic = parts[1]
                    info = parts[2]
                    result = agent.learn(topic, info)
                else:
                    result = "Usage: learn [topic] [information]"
            elif lower.startswith("recall "):
                topic = user_input[7:].strip()
                result = agent.recall(topic)
            elif lower.startswith("search "):
                query = user_input[7:].strip()
                result = agent.search_knowledge(query)
            
            # Task scheduling
            elif lower.startswith("schedule "):
                # Parse: schedule command in seconds
                parts = user_input.split()
                if "in" in parts:
                    cmd_parts = parts[1:parts.index("in")]
                    cmd = " ".join(cmd_parts)
                    delay = int(parts[parts.index("in") + 1])
                    result = agent.schedule_task(cmd, delay)
                else:
                    result = "Usage: schedule [command] in [seconds]"
            elif lower == "tasks":
                result = agent.list_tasks()
            
            # System
            elif lower == "status":
                result = agent.get_system_status()
            
            # Shell commands
            elif lower in ['pwd', 'ls', 'cd']:
                if lower == 'pwd':
                    result = str(agent.current_path)
                elif lower == 'ls':
                    result = agent.execute_command("ls -la")
                elif lower.startswith('cd '):
                    path = user_input[3:].strip()
                    result = agent.goto(path)
            
            elif lower.startswith("install "):
                pkg = user_input[8:].strip()
                result = "✅ Installed" if agent._ensure_package(pkg) else "❌ Failed"
            
            # Default: execute as shell command
            else:
                result = agent.execute_command(user_input)
            
            print(f"\n🤖:\n{result}\n")
            
        except KeyboardInterrupt:
            print("\n\n⚠️ Interrupted. Type 'exit' to quit.")
        except Exception as e:
            print(f"\n❌ Error: {e}\n")

if __name__ == "__main__":
    main()