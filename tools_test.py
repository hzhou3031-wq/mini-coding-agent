from tools import render_tools_description, execute_tool

print(render_tools_description())
print("---")
print(execute_tool("list_dir", {"path": "."}))
print("---")
print(execute_tool("write_file", {"path": "hi.txt", "content": "hello"}, allowed=["list_dir"]))