
from google.colab import drive
drive.mount('/content/drive')

#===========================

from huggingface_hub import notebook_login

notebook_login()

#============================
!pip install torchsde

import torch
import soundfile as sf
from diffusers import StableAudioPipeline

#===========================

pipe = StableAudioPipeline.from_pretrained("stabilityai/stable-audio-open-1.0", torch_dtype=torch.float16)
pipe = pipe.to("cuda")

# define the prompts
prompt = "The sound of a hammer hitting a wooden surface."
negative_prompt = "Low quality."

# set the seed for generator
generator = torch.Generator("cuda").manual_seed(0)

# run the generation
audio = pipe(
    prompt,
    negative_prompt=negative_prompt,
    num_inference_steps=200,
    audio_end_in_s=10.0,
    num_waveforms_per_prompt=3,
    generator=generator,
).audios

output = audio[0].T.float().cpu().numpy()
sf.write("hammer.wav", output, pipe.vae.sampling_rate)

#====== frontend gradio =======
import torch
import soundfile as sf
import gradio as gr
from diffusers import StableAudioPipeline

# Load the model
pipe = StableAudioPipeline.from_pretrained(
    "stabilityai/stable-audio-open-1.0",
    torch_dtype=torch.float16
)

pipe = pipe.to("cuda")

# Audio generation function
def generate_audio(prompt, negative_prompt, duration):

    generator = torch.Generator("cuda").manual_seed(0)

    audio = pipe(
        prompt,
        negative_prompt=negative_prompt,
        num_inference_steps=200,
        audio_end_in_s=duration,
        num_waveforms_per_prompt=1,
        generator=generator,
    ).audios

    output = audio[0].T.float().cpu().numpy()

    file_path = "generated_audio.wav"
    sf.write(file_path, output, pipe.vae.sampling_rate)

    return file_path


# Gradio UI
demo = gr.Interface(
    fn=generate_audio,
    inputs=[
        gr.Textbox(label="Audio Prompt", placeholder="Example: Sound of rain falling on a roof"),
        gr.Textbox(label="Negative Prompt", value="Low quality"),
        gr.Slider(1, 20, value=10, label="Audio Duration (seconds)")
    ],
    outputs=gr.Audio(label="Generated Audio"),
    title="AI Audio Generator",
    description="Generate realistic sounds using Stable Audio AI model"
)

demo.launch()







