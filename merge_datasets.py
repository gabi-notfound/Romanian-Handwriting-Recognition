from pathlib import Path
import pandas as pd

raw_dataset = Path('raw_datasets')
dataset = Path('dataset')
dataset.mkdir(exist_ok=True)
(dataset / 'images').mkdir(exist_ok=True)
print(dataset)
df = pd.DataFrame(columns=['filename','label','writer_id'])

for directory in raw_dataset.iterdir():
    if directory.is_dir():
        images = directory / 'images'
        labels = directory / 'labels.csv'
        print(labels)

        
        for image in images.glob('*.png'):
            image.copy_into(dataset/'images')

        df_writer = pd.read_csv(labels)
        df = pd.concat([df, df_writer], axis=0, ignore_index=True)

df.to_csv(dataset/'labels.csv', index=False)

print(f'Total images: {len(df)}')
print(f'Number of writers: {df['writer_id'].nunique()}')