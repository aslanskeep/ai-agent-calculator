import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes or overwrites a file at the specified path with the provided content, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path of the file to write, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to be written to the file"
                
            )
        },
      required=["file_path", "content"],
    )
)

def write_file(working_directory, file_path, content):

    full_path = os.path.join(working_directory, file_path)

    abs_work = os.path.abspath(working_directory)

    abs_target = os.path.abspath(full_path)


    inside = os.path.commonpath([abs_work, abs_target]) == abs_work

    if not inside:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        

    try:

        
        if not os.path.exists(abs_target):
            
            path_to_target = os.path.dirname(abs_target)
            
            os.makedirs(path_to_target, exist_ok=True)
        
        with open(abs_target, "w") as f:
                f.write(content)
    
    except Exception as e:
        return f"Error: {e}"

    return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'