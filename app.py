import os
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse
import subprocess

app = FastAPI()

# Create the "output/video" directory if it doesn't exist
os.makedirs("input/video", exist_ok=True)

@app.post("/upload_video/")
async def upload_video(file: UploadFile = File(...)):
    try:
        contents = await file.read()  # Read the contents of the file
        video_path = f"input/video/{file.filename}"  
        with open(video_path, "wb") as f:
            f.write(contents)  # Write the contents to the output directory

        # Execute the Python scripts
        # execute_script("i3d", video_path) 
        execute_script("vggish", video_path)

        return {"filename": file.filename}
    except Exception:
        return {"message": "There was an error uploading the video"}
    
def execute_script(feature_type, video_path):
    command = [
        "python", 
        "main.py", 
        f"feature_type={feature_type}",
        "device=cuda",
        "on_extraction=save_numpy",
        f"video_paths={video_path}",
        "stack_size=16",  # Make sure these are consistent 
        "step_size=16"   # with your 'main.py' requirements 
    ]
    print(f"{command}")
    try:
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"Script execution for {feature_type} completed successfully.")
        else:
            print(f"Script execution for {feature_type} failed. Error: {result.stderr}")
    except subprocess.CalledProcessError as e:
        print(f"Script execution for {feature_type} failed. Error: {e}")


@app.get("/videos/{video_name}")
async def get_video(video_name: str):
    video_path = f"output/video/{video_name}"
    if os.path.exists(video_path):
        return FileResponse(video_path)
    else:
        return {"message": "Video not found"}

