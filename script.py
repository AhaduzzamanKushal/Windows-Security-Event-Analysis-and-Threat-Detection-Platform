# I need to fix the Unicode escape error in the PowerShell command
# The issue is with backslashes in the registry paths being interpreted as Unicode escapes

# Let me create the corrected version of the security_monitor.py file
security_monitor_fixed = '''
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
from tkinter import font
import subprocess
import winreg
import json
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os
import datetime
from threading import Thread
import sys

class SecurityMonitorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PC Security Monitor - Event ID & Software Scanner")
        self.root.geometry("1000x700")
        self.root.configure(bg="#2c3e50")
        
        # Configure styles
        self.setup_styles()
        
        # Suspicious event IDs (common malicious/suspicious activities)
        self.suspicious_event_ids = {
            4624: "Successful Logon (check for unusual times/sources)",
            4625: "Failed Logon (potential brute force)",
            4648: "Logon using explicit credentials",
            4672: "Administrative privileges assigned",
            4697: "Service installed (potential persistence)",
            4698: "Scheduled task created",
            4699: "Scheduled task deleted", 
            4700: "Scheduled task enabled",
            4701: "Scheduled task disabled",
            4702: "Scheduled task updated",
            4719: "System audit policy changed",
            4720: "User account created",
            4726: "User account deleted",
            4728: "User added to security-enabled global group",
            4732: "User added to security-enabled local group",
            4738: "User account changed",
            4756: "User added to security-enabled universal group",
            5140: "Network share accessed",
            5145: "Network share checked for access permissions"
        }
        
        # Suspicious software patterns
        self.suspicious_software = [
            "anydesk", "teamviewer", "logmein", "chrome remote desktop",
            "putty", "winscp", "filezilla", "vnc", "radmin",
            "netcat", "ncat", "socat", "wireshark", "nmap",
            "metasploit", "burp", "sqlmap", "nikto", "dirb",
            "mimikatz", "powersploit", "empire", "cobalt strike",
            "tor browser", "psexec", "procdump", "accesschk"
        ]
        
        self.event_results = []
        self.software_results = []
        self.suspicious_findings = []
        
        self.create_widgets()
        
    def setup_styles(self):
        self.title_font = font.Font(family="Arial", size=16, weight="bold")
        self.button_font = font.Font(family="Arial", size=11, weight="bold")
        self.text_font = font.Font(family="Consolas", size=10)
        
    def create_widgets(self):
        # Main title
        title_frame = tk.Frame(self.root, bg="#2c3e50")
        title_frame.pack(pady=10)
        
        title_label = tk.Label(title_frame, text="🔍 PC Security Monitor", 
                              font=self.title_font, fg="white", bg="#2c3e50")
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame, text="Event ID & Software Security Scanner", 
                                 font=("Arial", 10), fg="#bdc3c7", bg="#2c3e50")
        subtitle_label.pack()
        
        # Main button frame
        button_frame = tk.Frame(self.root, bg="#2c3e50")
        button_frame.pack(pady=20)
        
        # Scan buttons
        self.event_btn = tk.Button(button_frame, text="🔍 Scan Event IDs", 
                                  command=self.scan_event_ids,
                                  font=self.button_font, bg="#3498db", fg="white",
                                  width=20, height=2, relief="raised", bd=3)
        self.event_btn.grid(row=0, column=0, padx=10, pady=5)
        
        self.software_btn = tk.Button(button_frame, text="💿 Scan Software", 
                                     command=self.scan_software,
                                     font=self.button_font, bg="#e74c3c", fg="white",
                                     width=20, height=2, relief="raised", bd=3)
        self.software_btn.grid(row=0, column=1, padx=10, pady=5)
        
        self.analyze_btn = tk.Button(button_frame, text="⚠️ Analyze Results", 
                                    command=self.analyze_results,
                                    font=self.button_font, bg="#f39c12", fg="white",
                                    width=20, height=2, relief="raised", bd=3)
        self.analyze_btn.grid(row=0, column=2, padx=10, pady=5)
        
        # Action buttons
        action_frame = tk.Frame(self.root, bg="#2c3e50")
        action_frame.pack(pady=10)
        
        self.report_btn = tk.Button(action_frame, text="📄 Generate Report", 
                                   command=self.generate_report,
                                   font=self.button_font, bg="#9b59b6", fg="white",
                                   width=18, height=2, relief="raised", bd=3)
        self.report_btn.grid(row=0, column=0, padx=10, pady=5)
        
        self.email_btn = tk.Button(action_frame, text="📧 Send Email", 
                                  command=self.send_email,
                                  font=self.button_font, bg="#27ae60", fg="white",
                                  width=18, height=2, relief="raised", bd=3)
        self.email_btn.grid(row=0, column=1, padx=10, pady=5)
        
        self.clear_btn = tk.Button(action_frame, text="🗑️ Clear Results", 
                                  command=self.clear_results,
                                  font=self.button_font, bg="#95a5a6", fg="white",
                                  width=18, height=2, relief="raised", bd=3)
        self.clear_btn.grid(row=0, column=2, padx=10, pady=5)
        
        # Results area with tabs
        self.create_results_area()
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready to scan...")
        status_bar = tk.Label(self.root, textvariable=self.status_var, 
                             relief=tk.SUNKEN, anchor=tk.W, bg="#34495e", fg="white")
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def create_results_area(self):
        # Notebook for tabs
        notebook_frame = tk.Frame(self.root, bg="#2c3e50")
        notebook_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.notebook = ttk.Notebook(notebook_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Event IDs tab
        self.event_frame = tk.Frame(self.notebook, bg="#ecf0f1")
        self.notebook.add(self.event_frame, text="Event IDs")
        
        self.event_text = scrolledtext.ScrolledText(self.event_frame, font=self.text_font,
                                                   bg="#2c3e50", fg="#ecf0f1", insertbackground="white")
        self.event_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Software tab
        self.software_frame = tk.Frame(self.notebook, bg="#ecf0f1")
        self.notebook.add(self.software_frame, text="Installed Software")
        
        self.software_text = scrolledtext.ScrolledText(self.software_frame, font=self.text_font,
                                                      bg="#2c3e50", fg="#ecf0f1", insertbackground="white")
        self.software_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Analysis tab
        self.analysis_frame = tk.Frame(self.notebook, bg="#ecf0f1")
        self.notebook.add(self.analysis_frame, text="Security Analysis")
        
        self.analysis_text = scrolledtext.ScrolledText(self.analysis_frame, font=self.text_font,
                                                      bg="#2c3e50", fg="#ecf0f1", insertbackground="white")
        self.analysis_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def scan_event_ids(self):
        self.status_var.set("Scanning Event IDs...")
        self.event_btn.config(state="disabled")
        
        def scan_thread():
            try:
                self.event_text.delete(1.0, tk.END)
                self.event_text.insert(tk.END, "🔍 SCANNING WINDOWS EVENT LOGS...\\n\\n")
                self.root.update()
                
                # Get recent event logs using PowerShell - FIXED Unicode issue with raw string
                powershell_cmd = r"""
                Get-WinEvent -LogName System,Security,Application | 
                Where-Object {$_.TimeCreated -gt (Get-Date).AddDays(-7)} | 
                Select-Object -First 1000 TimeCreated,Id,LogName,LevelDisplayName,Message | 
                ConvertTo-Json
                """
                
                try:
                    result = subprocess.run(['powershell', '-Command', powershell_cmd], 
                                          capture_output=True, text=True, timeout=60)
                    
                    if result.returncode == 0 and result.stdout:
                        events = json.loads(result.stdout)
                        if not isinstance(events, list):
                            events = [events]
                        
                        self.event_results = events
                        
                        self.event_text.insert(tk.END, f"Found {len(events)} recent events\\n")
                        self.event_text.insert(tk.END, "=" * 60 + "\\n\\n")
                        
                        # Group by Event ID
                        event_counts = {}
                        for event in events[:100]:  # Show first 100
                            event_id = event.get('Id', 'Unknown')
                            if event_id in event_counts:
                                event_counts[event_id] += 1
                            else:
                                event_counts[event_id] = 1
                        
                        self.event_text.insert(tk.END, "EVENT ID SUMMARY:\\n")
                        for event_id, count in sorted(event_counts.items()):
                            status = "⚠️ SUSPICIOUS" if event_id in self.suspicious_event_ids else "✅ Normal"
                            self.event_text.insert(tk.END, f"ID {event_id}: {count} occurrences - {status}\\n")
                        
                        self.event_text.insert(tk.END, "\\n" + "=" * 60 + "\\n")
                        self.event_text.insert(tk.END, "RECENT EVENTS DETAILS:\\n\\n")
                        
                        for i, event in enumerate(events[:20]):  # Show details of first 20
                            time_created = event.get('TimeCreated', 'Unknown')
                            event_id = event.get('Id', 'Unknown')
                            log_name = event.get('LogName', 'Unknown')
                            level = event.get('LevelDisplayName', 'Unknown')
                            message = event.get('Message', 'No message')[:200] + "..." if len(event.get('Message', '')) > 200 else event.get('Message', 'No message')
                            
                            self.event_text.insert(tk.END, f"[{i+1}] Time: {time_created}\\n")
                            self.event_text.insert(tk.END, f"    Event ID: {event_id} | Log: {log_name} | Level: {level}\\n")
                            self.event_text.insert(tk.END, f"    Message: {message}\\n\\n")
                    
                    else:
                        # Fallback method using wevtutil
                        self.event_text.insert(tk.END, "PowerShell method failed, using wevtutil...\\n\\n")
                        
                        logs = ['System', 'Security', 'Application']
                        all_events = []
                        
                        for log in logs:
                            cmd = f'wevtutil qe {log} /c:100 /rd:true /f:text'
                            try:
                                result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
                                if result.stdout:
                                    all_events.append(f"=== {log} LOG ===\\n{result.stdout}\\n\\n")
                            except subprocess.TimeoutExpired:
                                all_events.append(f"=== {log} LOG ===\\nTimeout occurred\\n\\n")
                        
                        for event in all_events:
                            self.event_text.insert(tk.END, event)
                            
                except json.JSONDecodeError:
                    self.event_text.insert(tk.END, "Error parsing JSON output\\n")
                except subprocess.TimeoutExpired:
                    self.event_text.insert(tk.END, "Timeout occurred while scanning events\\n")
                except Exception as e:
                    self.event_text.insert(tk.END, f"Error: {str(e)}\\n")
                    
            except Exception as e:
                self.event_text.insert(tk.END, f"Error scanning events: {str(e)}\\n")
            
            self.status_var.set("Event ID scan completed")
            self.event_btn.config(state="normal")
        
        Thread(target=scan_thread, daemon=True).start()
    
    def scan_software(self):
        self.status_var.set("Scanning installed software...")
        self.software_btn.config(state="disabled")
        
        def scan_thread():
            try:
                self.software_text.delete(1.0, tk.END)
                self.software_text.insert(tk.END, "💿 SCANNING INSTALLED SOFTWARE...\\n\\n")
                self.root.update()
                
                installed_software = []
                
                # Method 1: Registry scanning - FIXED Unicode issue with raw strings
                try:
                    registry_paths = [
                        r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall",
                        r"SOFTWARE\\WOW6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall"
                    ]
                    
                    for path in registry_paths:
                        try:
                            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                                for i in range(winreg.QueryInfoKey(key)[0]):
                                    try:
                                        subkey_name = winreg.EnumKey(key, i)
                                        with winreg.OpenKey(key, subkey_name) as subkey:
                                            try:
                                                name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                                                try:
                                                    version = winreg.QueryValueEx(subkey, "DisplayVersion")[0]
                                                except FileNotFoundError:
                                                    version = "Unknown"
                                                try:
                                                    publisher = winreg.QueryValueEx(subkey, "Publisher")[0]
                                                except FileNotFoundError:
                                                    publisher = "Unknown"
                                                
                                                installed_software.append({
                                                    'name': name,
                                                    'version': version,
                                                    'publisher': publisher
                                                })
                                            except FileNotFoundError:
                                                continue
                                    except (OSError, FileNotFoundError):
                                        continue
                        except FileNotFoundError:
                            continue
                            
                except Exception as e:
                    self.software_text.insert(tk.END, f"Registry scan error: {str(e)}\\n")
                
                # Method 2: PowerShell Get-ItemProperty (fallback) - FIXED Unicode issue
                if not installed_software:
                    try:
                        ps_cmd = r"""
                        Get-ItemProperty 'HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*' | 
                        Where-Object DisplayName | 
                        Select-Object DisplayName, DisplayVersion, Publisher | 
                        ConvertTo-Json
                        """
                        
                        result = subprocess.run(['powershell', '-Command', ps_cmd], 
                                              capture_output=True, text=True, timeout=60)
                        
                        if result.returncode == 0 and result.stdout:
                            ps_data = json.loads(result.stdout)
                            if not isinstance(ps_data, list):
                                ps_data = [ps_data]
                                
                            for item in ps_data:
                                installed_software.append({
                                    'name': item.get('DisplayName', 'Unknown'),
                                    'version': item.get('DisplayVersion', 'Unknown'),
                                    'publisher': item.get('Publisher', 'Unknown')
                                })
                    except Exception as e:
                        self.software_text.insert(tk.END, f"PowerShell scan error: {str(e)}\\n")
                
                # Store results
                self.software_results = installed_software
                
                # Display results
                if installed_software:
                    self.software_text.insert(tk.END, f"Found {len(installed_software)} installed programs\\n")
                    self.software_text.insert(tk.END, "=" * 60 + "\\n\\n")
                    
                    for i, software in enumerate(sorted(installed_software, key=lambda x: x['name'].lower())):
                        self.software_text.insert(tk.END, f"[{i+1}] {software['name']}\\n")
                        self.software_text.insert(tk.END, f"     Version: {software['version']}\\n")
                        self.software_text.insert(tk.END, f"     Publisher: {software['publisher']}\\n\\n")
                else:
                    self.software_text.insert(tk.END, "No software found or access denied\\n")
                    
            except Exception as e:
                self.software_text.insert(tk.END, f"Error scanning software: {str(e)}\\n")
            
            self.status_var.set("Software scan completed")
            self.software_btn.config(state="normal")
        
        Thread(target=scan_thread, daemon=True).start()
    
    def analyze_results(self):
        self.analysis_text.delete(1.0, tk.END)
        self.analysis_text.insert(tk.END, "🔍 SECURITY ANALYSIS REPORT\\n")
        self.analysis_text.insert(tk.END, "=" * 60 + "\\n\\n")
        
        self.suspicious_findings = []
        
        # Analyze Event IDs
        if hasattr(self, 'event_results') and self.event_results:
            self.analysis_text.insert(tk.END, "⚠️ SUSPICIOUS EVENT ID ANALYSIS:\\n\\n")
            
            event_counts = {}
            for event in self.event_results:
                event_id = event.get('Id', 'Unknown')
                if event_id in event_counts:
                    event_counts[event_id] += 1
                else:
                    event_counts[event_id] = 1
            
            suspicious_events_found = False
            for event_id, count in event_counts.items():
                if event_id in self.suspicious_event_ids:
                    suspicious_events_found = True
                    description = self.suspicious_event_ids[event_id]
                    severity = "HIGH" if event_id in [4625, 4697, 4698, 4719, 4720] else "MEDIUM"
                    
                    finding = f"Event ID {event_id}: {description} (Count: {count}, Severity: {severity})"
                    self.suspicious_findings.append(finding)
                    
                    self.analysis_text.insert(tk.END, f"🚨 Event ID {event_id}: {description}\\n")
                    self.analysis_text.insert(tk.END, f"   Occurrences: {count} | Severity: {severity}\\n\\n")
            
            if not suspicious_events_found:
                self.analysis_text.insert(tk.END, "✅ No suspicious event IDs detected in recent logs\\n\\n")
        else:
            self.analysis_text.insert(tk.END, "❌ No event data available for analysis\\n\\n")
        
        # Analyze Software
        if hasattr(self, 'software_results') and self.software_results:
            self.analysis_text.insert(tk.END, "🔍 SUSPICIOUS SOFTWARE ANALYSIS:\\n\\n")
            
            suspicious_software_found = False
            for software in self.software_results:
                software_name = software['name'].lower()
                
                for suspicious in self.suspicious_software:
                    if suspicious in software_name:
                        suspicious_software_found = True
                        risk_level = "HIGH" if suspicious in ["anydesk", "teamviewer", "mimikatz", "metasploit"] else "MEDIUM"
                        
                        finding = f"Suspicious Software: {software['name']} (Risk: {risk_level})"
                        self.suspicious_findings.append(finding)
                        
                        self.analysis_text.insert(tk.END, f"⚠️ {software['name']}\\n")
                        self.analysis_text.insert(tk.END, f"   Version: {software['version']}\\n")
                        self.analysis_text.insert(tk.END, f"   Publisher: {software['publisher']}\\n")
                        self.analysis_text.insert(tk.END, f"   Risk Level: {risk_level}\\n")
                        self.analysis_text.insert(tk.END, f"   Reason: Matches pattern '{suspicious}'\\n\\n")
                        break
            
            if not suspicious_software_found:
                self.analysis_text.insert(tk.END, "✅ No suspicious software detected\\n\\n")
        else:
            self.analysis_text.insert(tk.END, "❌ No software data available for analysis\\n\\n")
        
        # Summary
        self.analysis_text.insert(tk.END, "📊 SUMMARY:\\n")
        self.analysis_text.insert(tk.END, f"Total suspicious findings: {len(self.suspicious_findings)}\\n")
        
        if self.suspicious_findings:
            self.analysis_text.insert(tk.END, "\\n🚨 RECOMMENDED ACTIONS:\\n")
            self.analysis_text.insert(tk.END, "1. Review all suspicious events and software\\n")
            self.analysis_text.insert(tk.END, "2. Investigate unauthorized remote access tools\\n")
            self.analysis_text.insert(tk.END, "3. Check for signs of compromise\\n")
            self.analysis_text.insert(tk.END, "4. Update security policies if needed\\n")
            self.analysis_text.insert(tk.END, "5. Consider additional monitoring\\n")
        else:
            self.analysis_text.insert(tk.END, "✅ System appears normal based on current scan\\n")
        
        self.status_var.set("Analysis completed")
    
    def generate_report(self):
        if not hasattr(self, 'suspicious_findings'):
            messagebox.showwarning("Warning", "Please run analysis first!")
            return
            
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"SecurityReport_{timestamp}.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("PC SECURITY MONITORING REPORT\\n")
                f.write("=" * 50 + "\\n\\n")
                f.write(f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n")
                f.write(f"Computer: {os.environ.get('COMPUTERNAME', 'Unknown')}\\n")
                f.write(f"User: {os.environ.get('USERNAME', 'Unknown')}\\n\\n")
                
                f.write("SUSPICIOUS FINDINGS:\\n")
                f.write("-" * 30 + "\\n")
                if self.suspicious_findings:
                    for i, finding in enumerate(self.suspicious_findings, 1):
                        f.write(f"{i}. {finding}\\n")
                else:
                    f.write("No suspicious activities detected\\n")
                
                f.write("\\n" + "=" * 50 + "\\n\\n")
                
                # Add detailed event data if available
                if hasattr(self, 'event_results') and self.event_results:
                    f.write("EVENT LOG DETAILS:\\n")
                    f.write("-" * 30 + "\\n")
                    for event in self.event_results[:50]:  # First 50 events
                        f.write(f"Time: {event.get('TimeCreated', 'Unknown')}\\n")
                        f.write(f"Event ID: {event.get('Id', 'Unknown')}\\n")
                        f.write(f"Log: {event.get('LogName', 'Unknown')}\\n")
                        f.write(f"Level: {event.get('LevelDisplayName', 'Unknown')}\\n")
                        message = event.get('Message', '')[:500]  # Limit message length
                        f.write(f"Message: {message}\\n\\n")
                
                # Add software list if available
                if hasattr(self, 'software_results') and self.software_results:
                    f.write("\\nINSTALLED SOFTWARE:\\n")
                    f.write("-" * 30 + "\\n")
                    for software in sorted(self.software_results, key=lambda x: x['name']):
                        f.write(f"Name: {software['name']}\\n")
                        f.write(f"Version: {software['version']}\\n")
                        f.write(f"Publisher: {software['publisher']}\\n\\n")
            
            messagebox.showinfo("Success", f"Report saved as {filename}")
            self.status_var.set(f"Report saved: {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save report: {str(e)}")
    
    def send_email(self):
        if not hasattr(self, 'suspicious_findings'):
            messagebox.showwarning("Warning", "Please run analysis first!")
            return
        
        # Create email dialog
        email_window = tk.Toplevel(self.root)
        email_window.title("Send Security Report")
        email_window.geometry("500x400")
        email_window.configure(bg="#2c3e50")
        
        tk.Label(email_window, text="Email Configuration", font=self.title_font,
                fg="white", bg="#2c3e50").pack(pady=10)
        
        # Form fields
        fields_frame = tk.Frame(email_window, bg="#2c3e50")
        fields_frame.pack(pady=10, padx=20, fill="x")
        
        tk.Label(fields_frame, text="From Email:", fg="white", bg="#2c3e50").grid(row=0, column=0, sticky="w")
        from_email = tk.Entry(fields_frame, width=40, font=self.text_font)
        from_email.grid(row=0, column=1, padx=(10,0), pady=2)
        
        tk.Label(fields_frame, text="App Password:", fg="white", bg="#2c3e50").grid(row=1, column=0, sticky="w")
        password = tk.Entry(fields_frame, width=40, show="*", font=self.text_font)
        password.grid(row=1, column=1, padx=(10,0), pady=2)
        
        tk.Label(fields_frame, text="To Email:", fg="white", bg="#2c3e50").grid(row=2, column=0, sticky="w")
        to_email = tk.Entry(fields_frame, width=40, font=self.text_font)
        to_email.grid(row=2, column=1, padx=(10,0), pady=2)
        
        tk.Label(fields_frame, text="SMTP Server:", fg="white", bg="#2c3e50").grid(row=3, column=0, sticky="w")
        smtp_server = tk.Entry(fields_frame, width=40, font=self.text_font)
        smtp_server.insert(0, "smtp.gmail.com")
        smtp_server.grid(row=3, column=1, padx=(10,0), pady=2)
        
        tk.Label(fields_frame, text="SMTP Port:", fg="white", bg="#2c3e50").grid(row=4, column=0, sticky="w")
        smtp_port = tk.Entry(fields_frame, width=40, font=self.text_font)
        smtp_port.insert(0, "587")
        smtp_port.grid(row=4, column=1, padx=(10,0), pady=2)
        
        def send_email_action():
            try:
                # Create the email
                msg = MIMEMultipart()
                msg['From'] = from_email.get()
                msg['To'] = to_email.get()
                msg['Subject'] = f"Security Report - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}"
                
                # Create email body
                body = f"""Security Monitoring Report
                
Computer: {os.environ.get('COMPUTERNAME', 'Unknown')}
User: {os.environ.get('USERNAME', 'Unknown')}
Scan Time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

SUSPICIOUS FINDINGS: {len(self.suspicious_findings)}

"""
                if self.suspicious_findings:
                    for i, finding in enumerate(self.suspicious_findings, 1):
                        body += f"{i}. {finding}\\n"
                else:
                    body += "No suspicious activities detected\\n"
                
                body += "\\n\\nThis is an automated security report. Please review the findings and take appropriate action if needed."
                
                msg.attach(MIMEText(body, 'plain'))
                
                # Connect to server and send email
                server = smtplib.SMTP(smtp_server.get(), int(smtp_port.get()))
                server.starttls()
                server.login(from_email.get(), password.get())
                text = msg.as_string()
                server.sendmail(from_email.get(), to_email.get(), text)
                server.quit()
                
                messagebox.showinfo("Success", "Email sent successfully!")
                email_window.destroy()
                self.status_var.set("Email sent successfully")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to send email: {str(e)}")
        
        # Buttons
        button_frame = tk.Frame(email_window, bg="#2c3e50")
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Send Email", command=send_email_action,
                 font=self.button_font, bg="#27ae60", fg="white",
                 width=15, height=2).pack(side="left", padx=10)
        
        tk.Button(button_frame, text="Cancel", command=email_window.destroy,
                 font=self.button_font, bg="#e74c3c", fg="white",
                 width=15, height=2).pack(side="left", padx=10)
        
        # Instructions
        instructions = """Instructions:
1. Use Gmail App Password (not regular password)
2. Enable 2-factor authentication on Gmail
3. Generate App Password in Google Account settings
4. Use the App Password in the password field"""
        
        tk.Label(email_window, text=instructions, fg="#bdc3c7", bg="#2c3e50",
                justify="left", font=("Arial", 9)).pack(pady=10)
    
    def clear_results(self):
        self.event_text.delete(1.0, tk.END)
        self.software_text.delete(1.0, tk.END)
        self.analysis_text.delete(1.0, tk.END)
        
        if hasattr(self, 'event_results'):
            self.event_results.clear()
        if hasattr(self, 'software_results'):
            self.software_results.clear()
        if hasattr(self, 'suspicious_findings'):
            self.suspicious_findings.clear()
        
        self.status_var.set("Results cleared")

def main():
    root = tk.Tk()
    app = SecurityMonitorGUI(root)
    
    # Center the window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    main()
'''

# Save the corrected file
with open("security_monitor_fixed.py", "w", encoding="utf-8") as f:
    f.write(security_monitor_fixed)

print("✅ FIXED: Unicode escape error in PowerShell commands!")
print("\nChanges made:")
print("🔧 Added raw string prefix (r'...') to PowerShell commands")
print("🔧 Fixed registry path strings to prevent Unicode escape issues")
print("🔧 Updated both Event ID and Software scanning methods")
print("\nFile created: security_monitor_fixed.py")
print("\n🚀 Now run: python security_monitor_fixed.py")