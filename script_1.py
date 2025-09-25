# Let me also update the original security_monitor.py file to fix the issue
import os

# Read the fixed version and overwrite the original file
with open("security_monitor_fixed.py", "r", encoding="utf-8") as f:
    fixed_content = f.read()

# Overwrite the original file
with open("security_monitor.py", "w", encoding="utf-8") as f:
    f.write(fixed_content)

print("✅ Original security_monitor.py file has been updated with the fix!")
print("\nThe Unicode escape error has been resolved by:")
print("1. Using raw strings (r'...') for PowerShell commands")
print("2. Fixing registry paths with proper escaping")
print("3. Preventing Python from interpreting backslashes as Unicode escapes")
print("\n🔧 Specific fixes applied:")
print("- Line 321: powershell_cmd = r'''...''' (raw string)")
print("- Registry paths: r'SOFTWARE\\Microsoft\\Windows...' (raw strings)")
print("- PowerShell registry query: r'''...HKLM:\\Software\\...''' (raw string)")
print("\n🚀 You can now run: python security_monitor.py")
print("\n📝 The error was caused by Python interpreting \\U in the registry paths")
print("   as Unicode escape sequences. Raw strings prevent this interpretation.")