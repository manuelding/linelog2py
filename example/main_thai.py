import sys

# Add parent directory to path so we can import linelog2py
sys.path.append("../linelog2py")

from linelog2py import *


def main():
    # Path to your Thai LINE chat file
    file_path = "example/chat_thai.txt"

    # Read messages - you can specify encoding='utf-8' if needed
    # messages = Reader.readFile(file_path)
    messages = Reader.readFile(file_path, encoding='utf-8')  # Force UTF-8 if necessary

    print(f"✅ Successfully parsed {len(messages)} messages\n")

    # Print first 30 messages for preview
    for i, msg in enumerate(messages[:30]):
        print(f"{i + 1:3d}. [{msg.time}] {msg.username} ({msg.kind.name})")
        for line in msg.textlines:
            print(f"     {line}")
        print("-" * 90)

    # Optional: Save full output to file (recommended for Thai text)
    with open("output_full.txt", "w", encoding="utf-8") as f:
        f.write(f"LINE Chat Log - Total messages: {len(messages)}\n")
        f.write("=" * 100 + "\n\n")
        for i, msg in enumerate(messages):
            f.write(f"{i + 1:4d}. [{msg.time}] {msg.username} ({msg.kind.name})\n")
            for line in msg.textlines:
                f.write(f"     {line}\n")
            f.write("-" * 100 + "\n\n")

    print("\n✅ Full output has been saved to 'output_full.txt'")


if __name__ == "__main__":
    main()