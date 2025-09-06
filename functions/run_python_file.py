import os
import subprocess
import sys
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a python file with the specified arguments, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The python file to run, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,           #
                description="A list of arguments for the python file",
                items=types.Schema(            
                    type=types.Type.STRING
                )
            )
        },
    ),
)

def run_python_file(working_directory, file_path, args=[]):

    full_path = os.path.join(working_directory, file_path)

    abs_work = os.path.abspath(working_directory)

    abs_target = os.path.abspath(full_path)


    inside = os.path.commonpath([abs_work, abs_target]) == abs_work

    if not inside:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory.'
    
    if not os.path.isfile(abs_target):
        return f'Error: File "{file_path}" not found.'
    
    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    
    if isinstance(args, str):
        args = [args]
    
    else:
        args = [str(a) for a in args]

    cmd = [sys.executable, abs_target, *args]
    
    try:
        cp = subprocess.run(cmd, cwd=abs_work, capture_output=True, text=True, timeout=30)

        stdout = cp.stdout or ""
        stderr = cp.stderr or ""

        if stdout == "" and stderr == "":
            return "No output produced."

        parts = []
        if stdout:
            parts.append(f"STDOUT: {stdout}")
        if stderr:
            parts.append(f"STDERR: {stderr}")
        if cp.returncode != 0:
            parts.append(f"Process exited with code {cp.returncode}")
        return "\n".join(parts)

    except Exception as e:
        return f"Error: executing Python file: {e}"

        


