# ---------------------------------------------------------
# Import required Python modules
# ---------------------------------------------------------

# 'os' is used for working with file paths and environment variables.
import os

# 'subprocess' allows Python to execute commands in the operating system's shell.
import subprocess

# MCPServer is the main class used to create our MCP server.
#
# MCP = Model Context Protocol
# It allows an AI application such as Claude Desktop to communicate
# with our Python application and call the tools we expose.
from mcp.server.mcpserver import MCPServer


# ---------------------------------------------------------
# Create the MCP Server
# ---------------------------------------------------------

# Create an MCP server named "terminal".
#
# This name is used to identify our MCP server inside Claude Desktop.
mcp = MCPServer("terminal")


# ---------------------------------------------------------
# Define the workspace directory
# ---------------------------------------------------------

# Define the directory where terminal commands are allowed to run.
#
# os.path.expanduser("~") converts "~" to the current user's home directory.
#
# For example:
# "~" becomes:
# C:\Users\rahul
#
# Therefore:
# "~/mcp/workspace"
#
# becomes:
# C:\Users\rahul\mcp\workspace
DEFAULT_WORKSPACE = os.path.expanduser("~/mcp/workspace")


# ---------------------------------------------------------
# Create an MCP Tool
# ---------------------------------------------------------

# @mcp.tool() tells MCP that the following Python function
# should be exposed as a tool that an AI client can call.
#
# Claude can therefore call:
#
#     run_command("dir")
#
# or:
#
#     run_command("python --version")
#
@mcp.tool()
async def run_command(command: str) -> str:
    """
    Execute a terminal command inside the configured workspace.

    The AI can call this function when it needs to execute
    a command in the workspace directory.

    Args:
        command:
            The terminal/shell command that should be executed.

    Returns:
        The output produced by the command.
        If the command produces an error, the error output is returned.
    """

    # -----------------------------------------------------
    # Try to execute the command
    # -----------------------------------------------------

    # try/except prevents the MCP server from crashing if
    # something goes wrong while executing the command.
    try:

        # subprocess.run() executes the command using the operating system.
        #
        # command:
        #     The command provided by Claude.
        #
        # shell=True:
        #     Execute the command through the system shell.
        #
        # cwd=DEFAULT_WORKSPACE:
        #     Run the command from our configured workspace directory.
        #
        # capture_output=True:
        #     Capture both stdout and stderr instead of printing them
        #     directly to the terminal.
        #
        # text=True:
        #     Return the command output as a normal Python string
        #     instead of bytes.
        result = subprocess.run(
            command,
            shell=True,
            cwd=DEFAULT_WORKSPACE,
            capture_output=True,
            text=True
        )

        # -------------------------------------------------
        # Return the command output
        # -------------------------------------------------

        # stdout = normal command output.
        #
        # stderr = error/warning output.
        #
        # "or" means:
        #   - Return stdout if it contains something.
        #   - Otherwise return stderr.
        return result.stdout or result.stderr

    # -----------------------------------------------------
    # Handle unexpected errors
    # -----------------------------------------------------

    except Exception as e:

        # Convert the Python exception into a string
        # and return it to the MCP client.
        return str(e)


# ---------------------------------------------------------
# Start the MCP Server
# ---------------------------------------------------------

# This condition ensures that the following code only runs
# when this file is executed directly.
#
# It will NOT run if main.py is imported by another Python file.
if __name__ == "__main__":

    # Start the MCP server using the STDIO transport.
    #
    # STDIO means communication happens through:
    #
    #     Standard Input  -> Claude → MCP Server
    #     Standard Output -> MCP Server → Claude
    #
    # Claude Desktop starts this Python process and communicates
    # with our MCP server through STDIO.
    mcp.run(transport="stdio")