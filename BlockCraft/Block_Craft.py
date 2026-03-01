from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
from perlin_noise import PerlinNoise as noise
import random
import math
import numpy as np

# Initialize Ursina
app = Ursina()

# Disabling options
window.exit_button.enabled = False
window.fps_counter.enabled = True
window.collider_counter.enabled = False
window.entity_counter.enabled = False
window.borderless = False
window.title = "Block craft 1.0"

# Variables
Terrain_size = 20
Terrain_height = 3
pnoise = noise(octaves = 3, seed = random.randint(0, 100))
CHUNK_SIZE = 16
CHUNK_HEIGHT = Terrain_height
CHUNK_WIDTH = Terrain_size
render_distance = 3

# Loading image
grass_block = load_texture('Grass.png')
dirt_block = load_texture('dirt.jpg')
stone_block = load_texture('stone.jpg')
wood_block = load_texture('wood.jpg')
Bedrock_block = load_texture('bedrock.png')
log = load_model('log.glb')
Blocks = [stone_block, dirt_block, grass_block ,wood_block]
place_blocks = [stone_block, dirt_block, grass_block, wood_block]
Placable_blocks = wood_block

# Update Function 
def update():
    global Placable_blocks

    if held_keys['escape']:
        application.quit()

    if held_keys['control']:
        player.speed = 7
    else:
        # Normal speed 
        player.speed = 5   

    if held_keys['shift']:
        player.height = 1
    else:
        # Normal height
        player.height = 2    
   # Change block type
    if held_keys['1']:
        Placable_blocks = stone_block
    if held_keys['2']:
        Placable_blocks = dirt_block
    if held_keys['3']:
        Placable_blocks = grass_block
    if held_keys['4']:
        Placable_blocks = wood_block  


def input(key):
    if key == 'right mouse up':
        # Raycast from camera (better for FPS)
        hit_info = raycast(
            camera.world_position,
            camera.forward,
            distance=5
        )

        # Preventing the player from placing blocks inside themselves
        if hit_info.hit:
            block_position = hit_info.entity.position + hit_info.normal
            if distance(block_position, player.position) > 1:
                Entity(
                    model='cube',
                    position= block_position,
                    texture=Placable_blocks,
                    collider='box',
                )

# Removing the block
    if key == 'left mouse up':
        hit_info = raycast(
            camera.world_position,
            camera.forward,
            distance=5
        )

        if hit_info.hit and hit_info.entity.texture in Blocks and hit_info.entity.texture != Bedrock_block:
            destroy(hit_info.entity)
        if hit_info.hit and hit_info.entity.model == log:
            destroy(hit_info.entity)    

# Terrain generation 
terrain_size = CHUNK_SIZE
for z in range(terrain_size):
    height = pnoise([z * 0.02]) * 10 + 7 * math.sin(z * 0.1) + 5
    height = math.floor(height) 
    for y in range(height):    
        for x in range(terrain_size):
            Entity(
                model='cube',
                position=(x, y, z),
                texture=Bedrock_block if y == 0 else Blocks[0] if y < height - 2 else Blocks[1] if y < height - 1 else Blocks[2],
                collider='mesh'
            )


# Creating new chunks as the player moves
def create_chunk(x_offset, z_offset):
    for z in range(terrain_size):
        height = pnoise([(z + z_offset) * 0.02]) * 10 + 7 * math.sin((z + z_offset) * 0.1) + 5
        height = math.floor(height) 
        for y in range(height):    
            for x in range(terrain_size):
                Entity(
                    model='cube',
                    position=(x + x_offset, y, z + z_offset),
                    texture=Bedrock_block if y == 0 else Blocks[0] if y < height - 2 else Blocks[1] if y < height - 1 else Blocks[2],
                    collider='mesh'
                )

created_chunks = set()      

# Making first person and it's properties 
player = FirstPersonController()
player.y = 30

# Sky
sky = Sky()
# Running the app
app.run()