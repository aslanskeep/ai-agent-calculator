import os
from google.genai import types
from config import MAX_CHARS

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Prints file content of the specified file truncated at 10000 characters, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to get file content from, relative to the working directory.",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):

    full_path = os.path.join(working_directory, file_path)

    abs_work = os.path.abspath(working_directory)

    abs_target = os.path.abspath(full_path)


    inside = os.path.commonpath([abs_work, abs_target]) == abs_work

    if not inside:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    
    
    if not os.path.isfile(abs_target):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    
    try:

        with open(abs_target, "r") as f:

            file_content_string = f.read(MAX_CHARS)
            next_char = f.read(1)
            if next_char:
                file_content_string= f'{file_content_string}[...File "{file_path}" truncated at 10000 characters]'
            
    except Exception as e:
        return f"Error: {e}"
            
    return file_content_string
        
        

        
