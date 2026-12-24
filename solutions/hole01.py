import sys
# Add what you can: sum every integer in the input.
nums = sys.stdin.read().replace(",", " ").split()
print(sum(int(n) for n in nums if n.lstrip("-").isdigit()))
