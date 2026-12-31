#Needed libraries for this project
import numpy as np
import pandas as pd
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageDraw
from pathlib import Path
from tkinter import simpledialog

#Setup Variables
alphabet = 'aăâbcdefghiîjklmnopqrsștțuvwxyz'
characters = list(alphabet + alphabet.upper())
characters_count = {char : 0 for char in characters}

samples_per_class = 20
image_size = 96
canvas_size = 192

#making the dataset directory, which contains the images and the csv file with the labels
dataset_dir = Path(__file__).resolve().parent / 'dataset'
image_dir = dataset_dir / 'images'
csv_path = dataset_dir / 'labels.csv'

image_dir.mkdir(parents=True, exist_ok = True)

if not csv_path.exists():
    df = pd.DataFrame(columns=['filename', 'label', 'writer_id'])
    df.to_csv(csv_path, index=False)

#reading the old dataset so that we can update it or put new images in it
df = pd.read_csv(csv_path)
for char, count in df['label'].value_counts().items():
    characters_count[char] = count


def next_character(): #chooses what chasracter comes next to draw in order for the dataset to be randomized and the writer to not draw the same letter by reflex
    minimum = min(characters_count.values())
    
    if minimum >= samples_per_class:
        return None

    possible_letters = [char for char in characters if characters_count[char] == minimum]
    
    return np.random.choice(possible_letters)


root = tk.Tk() #Using tkinter for a quick interface
root.title('Romanian handwriting recognition dataset collection')
root.geometry('500x640')

#Asking for the writer ID
writer_id = simpledialog.askinteger(
    'Writer ID',
    'Enter your writer ID:',
    parent=root,
    minvalue=1
)
if writer_id is None:
    root.destroy()
    raise SystemExit

writer_data = df[df['writer_id'] == writer_id]

for char, count in writer_data['label'].value_counts().items():
    characters_count[char] = count


curent_char = next_character()
if curent_char is None:
    case = 'Done!'
else:
    case = 'UPPERCASE' if curent_char.isupper() else 'LOWERCASE'

label = tk.Label(  #Making the label that says what letter to draw
    master=root,
    text=curent_char,
    font=('Georgia', 40, 'bold')
)
case_label = tk.Label(
    master=root,
    text=case,
    font=('Georgia', 20, 'bold')
)
label.pack(pady=20)
case_label.pack(pady=18)

canvas = tk.Canvas( #making the canvas where you draw the letter
    master=root,
    width=canvas_size,
    height=canvas_size,
    bg='White',
    highlightthickness=1,
    highlightbackground='gray'
)
canvas.pack()

def draw_guidelines():
    for position in [0.15, 0.40, 0.65, 0.90]:
        y = canvas_size * position

        canvas.create_line(0, y, canvas_size, y, fill="#a2bddb", width=1)

draw_guidelines()

#Initializing the PIL image
image = Image.new('L', (canvas_size, canvas_size), 255)
drawing = ImageDraw.Draw(image)

last_x = None
last_y = None
last_saved = None #used for undoing a wrong draw

def start_drawing(event): #Initialising drawing
    global last_x, last_y
    last_x = event.x
    last_y = event.y
    radius = 5
    canvas.create_oval(event.x - radius, event.y - radius,
                        event.x + radius, event.y + radius,
                        fill='black', outline='')
    drawing.ellipse((event.x - radius, event.y - radius,
                    event.x + radius, event.y + radius),
                    fill = 0)

def draw(event): #Actually drawing the letters using lines
    global last_x, last_y

    canvas.create_line(
        last_x, last_y,
        event.x, event.y,
        fill='BLACK',
        width=10,
        capstyle=tk.ROUND
    )

    drawing.line((last_x, last_y, event.x, event.y), fill=0, width=10)
    last_x = event.x
    last_y = event.y

def clear_drawing(): #Clear the whole canvas
    global image, drawing, last_x, last_y

    canvas.delete('all')
    draw_guidelines()

    image = Image.new('L', (canvas_size, canvas_size), 255)
    drawing = ImageDraw.Draw(image)

    last_x = None
    last_y = None


def image_save(): #Saves the current canvas into a png of size given by the image_size variable
    global curent_char, last_saved, case
    if curent_char == None:
        return
    
    if image.getextrema() == (255, 255):
        return 

    #Generating filename
    image_id = sum(characters_count.values()) + 1

    while (image_dir / f'{writer_id}_{image_id:06d}.png').exists():
        image_id += 1

    filename = f'{writer_id}_{image_id:06d}.png'

    #Resizing image and saving it
    resize_image = image.resize((image_size, image_size), Image.Resampling.LANCZOS)
    resize_image.save(image_dir / filename)

    #Save the label
    new_row = pd.DataFrame({
        'filename' : filename,
        'label' : curent_char,
        'writer_id' : [writer_id]
    })

    new_row.to_csv(
        csv_path,
        mode='a',
        header=False,
        index=False
    )

    last_saved = (filename, curent_char) #updating last saved image

    #Update progress
    characters_count[curent_char] += 1

    curent_char = next_character()
    if curent_char is None:
        case = 'Done!'
    else:
        case = 'UPPERCASE' if curent_char.isupper() else 'LOWERCASE'
    clear_drawing()

    if curent_char is None:
        label.config(text='Dataset complete!!!')
        case_label.config(text='Done!')
    else:
        label.config(text=curent_char)
        case_label.config(text=case)
    update_progress()

def undo_last_image():
    global curent_char, last_saved, case

    if last_saved is None:
        return

    filename, char = last_saved

    df = pd.read_csv(csv_path)

    df = df[df['filename'] != filename]
    df.to_csv(csv_path, index=False)

    (image_dir / filename).unlink(missing_ok=True)

    characters_count[char] -= 1
    curent_char = char
    case = 'UPPERCASE' if curent_char.isupper() else 'LOWERCASE'


    last_saved = None
    clear_drawing()
    label.config(text=curent_char)
    case_label.config(text=case)
    update_progress()

def update_progress():
    collected = sum(characters_count.values())

    progress_label.config(text=f'Total: {collected}/{total_samples}')
    progress_bar['value'] = collected

    if curent_char is not None:
        class_progress.config(text=f'{curent_char}: {characters_count[curent_char]}/{samples_per_class}')
    else:
        class_progress.config(text='Dataset complete!!')

def skip_character():
    global curent_char

    if curent_char is None:
        return

    
    curent_char = next_character()
    if curent_char is None:
        case = 'Done!'
    else:
        case = 'UPPERCASE' if curent_char.isupper() else 'LOWERCASE'
    

    clear_drawing()
    
    case_label.config(text=case)
    label.config(text=curent_char)
    update_progress()

def show_statistics():
    stats_window = tk.Toplevel(root)
    stats_window.title('Dataset Statistics')
    stats_window.geometry('350x650')

    df = pd.read_csv(csv_path)

    writer_stats = df.groupby('writer_id').agg(
        samples = ('label', 'size'),
        classes = ('label', 'nunique')
    )

    writer_tree = ttk.Treeview(
        master=stats_window,
        columns = ('writer', 'samples', 'classes'),
        show='headings',
        height=5
    )

    writer_tree.heading('writer', text='Writer ID')
    writer_tree.heading('samples', text='Samples')
    writer_tree.heading('classes', text='Classes')

    for column in writer_tree['columns']:
        writer_tree.column(column, width=100, anchor='center')

    for writer, row in writer_stats.iterrows():
        writer_tree.insert('', 'end', values=(
            writer,
            row['samples'],
            row['classes']
        ))
    writer_tree.pack(pady=10, fill='x')

    tree = ttk.Treeview(
        master=stats_window,
        columns=('character', 'samples', 'remaining'),
        show = 'headings'
    )

    tree.heading('character', text='Character')
    tree.heading('samples', text='Samples'),
    tree.heading('remaining', text='Remaining')

    for column in tree['columns']:
        tree.column(column, width=100, anchor='center')

    for char in characters:
        tree.insert('', 'end', values=(
            char, characters_count[char], samples_per_class - characters_count[char]
        ))

    scrollbar = ttk.Scrollbar(
        master=stats_window,
        orient='vertical',
        command=tree.yview
    )

    tree.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side='right', fill='y')
    tree.pack(fill='both', expand=True)

#Binding the canvas functions to left mouse buttons
canvas.bind('<Button-1>', start_drawing)
canvas.bind('<B1-Motion>', draw)

#Making the save, clear, skip and stats buttons and putting them on the canvas
save_button = tk.Button(master=root, text='Save', command=image_save) #creating the buttons and assigning them the functions
save_button.pack(pady=10)

clear_button = tk.Button(master=root, text='Clear/Retry', command=clear_drawing)
clear_button.pack(pady=5)

skip_button = tk.Button(master=root, text='Skip', command=skip_character)
skip_button.pack(pady=5)

stats_button = tk.Button(master=root, text='Statistics', command=show_statistics)
stats_button.pack(pady=5)

#Binding the save, clear, skip and undo functions to enter/backspace/Space/Ctrl+z keys
root.bind('<Return>', lambda event: image_save()) 
root.bind('<BackSpace>', lambda event: clear_drawing())
root.bind('<space>', lambda event: skip_character())
root.bind('<Control-z>', lambda event: undo_last_image())

#Creating the progress bar
total_samples = len(characters) * samples_per_class

progress_label = tk.Label(root)
progress_label.pack(pady=5)

progress_bar = ttk.Progressbar(
    master=root,
    length=192,
    maximum=total_samples,
    mode='determinate'
)
progress_bar.pack()

class_progress = tk.Label(root)
class_progress.pack(pady=5)

update_progress()
root.mainloop() #starts the interface