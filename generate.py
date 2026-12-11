from PIL import Image, ImageDraw
import math
import os
from datetime import datetime, timedelta
import random
import json
from prompt_builder import gene_t2i_prompt

class ClockImageGenerator:
    def __init__(self, face_path, hour_hand_path, minute_hand_path, second_hand_path):
        self.face_image = Image.open(face_path).convert("RGBA")
        self.hour_hand = Image.open(hour_hand_path).convert("RGBA")
        self.minute_hand = Image.open(minute_hand_path).convert("RGBA")
        if second_hand_path is not None:
            self.second_hand = Image.open(second_hand_path).convert("RGBA")

        self.width, self.height = self.face_image.size
        self.center_x = self.width // 2
        self.center_y = self.height // 2
    
    def rotate_hand(self, hand_image, angle):
        rotated = hand_image.rotate(-angle, resample=Image.BICUBIC, expand=True)
        
        new_width, new_height = rotated.size
        new_center_x = new_width // 2
        new_center_y = new_height // 2
        
        position = (
            self.center_x - new_center_x,
            self.center_y - new_center_y
        )
        
        return rotated, position
    
    def calculate_angles(self, hour, minute, second):
        hour = hour % 12
        
        hour_angle = hour * 30 + minute * 0.5
        if second is not None:
            minute_angle = minute * 6 + second * 0.1
            second_angle = second * 6
            return hour_angle, minute_angle, second_angle
        else:
            minute_angle = minute * 6
            second_angle = None
            return hour_angle, minute_angle, second_angle

    def add_white_background(self, image):
        #White background
        background = Image.new('RGB', image.size, (255, 255, 255))
        background.paste(image, (0, 0), image)
        
        return background
    
    def generate_clock_image(self, hour, minute, second, resize=None, output_path=None, format='jpg'):
        clock_image = self.face_image.copy()
        
        hour_angle, minute_angle, second_angle = self.calculate_angles(hour, minute, second)
        
        rotated_hour, hour_pos = self.rotate_hand(self.hour_hand, hour_angle)
        clock_image.paste(rotated_hour, hour_pos, rotated_hour)
        
        rotated_minute, minute_pos = self.rotate_hand(self.minute_hand, minute_angle)
        clock_image.paste(rotated_minute, minute_pos, rotated_minute)

        if second is not None:
            rotated_second, second_pos = self.rotate_hand(self.second_hand, second_angle)
            clock_image.paste(rotated_second, second_pos, rotated_second)

        if resize:
            clock_image = clock_image.resize(resize)

        if format.lower() == 'jpg':
            clock_image = clock_image = self.add_white_background(clock_image)
            clock_image.save(output_path, 'JPEG')
        else:
            clock_image.save(output_path)
        
        return clock_image

def create_metadata(h, m, s, size, path):
    data = {
        "rel_path": str(path),
        "size": "[{}, {}]".format(size[0], size[1]),
        "time": "%02d:%02d:%02d" % (h, m, s) if s is not None else "%02d:%02d" % (h, m),
        "hour": '%02d' % (h),
        "minute": '%02d' % (m),
        "second": '%02d' % (s) if s is not None else None
        }
    return data
    
if __name__ == "__main__":
    i2t_folder = './image/i2t'
    t2i_folder = './image/t2i'
    if not os.path.exists(i2t_folder):
        os.mkdir(i2t_folder)
    if not os.path.exists(t2i_folder):
        os.mkdir(t2i_folder)

    kits_dir = './kits'
    sec_num = 4
    size = (512, 512)
    has_do_list = []
    
    print('Generating images ......')
    for kit in os.listdir(kits_dir):
        kit_ID = kit.split('_')[-1]
        if kit_ID in has_do_list:
            print(f'{kit_ID} has been generated, continue!')
            continue
        face_path = os.path.join(kits_dir, kit, "clock_face.png")
        
        hour_hand_path=os.path.join(kits_dir, kit, "hour_hand.png")
        t2i_hour_hand_path=os.path.join(kits_dir, kit, "hour_hand_w.png")
        if not os.path.isfile(t2i_hour_hand_path):
            t2i_hour_hand_path=os.path.join(kits_dir, kit, "hour_hand.png")
            
        minute_hand_path=os.path.join(kits_dir, kit, "minute_hand.png")
        t2i_minute_hand_path=os.path.join(kits_dir, kit, "minute_hand_w.png")
        if not os.path.isfile(t2i_minute_hand_path):
            t2i_minute_hand_path=os.path.join(kits_dir, kit, "minute_hand.png")
            
        if kit_ID.startswith('A'):
            second_hand_path=os.path.join(kits_dir, kit, "second_hand.png")
            t2i_second_hand_path=os.path.join(kits_dir, kit, "second_hand_w.png")
            if not os.path.isfile(t2i_second_hand_path):
                t2i_second_hand_path=os.path.join(kits_dir, kit, "second_hand.png")
        else:
            second_hand_path=None
            t2i_second_hand_path=None

        generator = ClockImageGenerator(
            face_path=face_path,
            hour_hand_path=hour_hand_path,
            minute_hand_path=minute_hand_path,
            second_hand_path=second_hand_path
        )

        t2i_generator = ClockImageGenerator(
            face_path=face_path,
            hour_hand_path=t2i_hour_hand_path,
            minute_hand_path=t2i_minute_hand_path,
            second_hand_path=t2i_second_hand_path
        )

        meta_data = []
        i2t_data = []
        t2i_data = []
    
        for h in range(12):
            if h == 0:
                h = 12
            for m in range(60):
                if sec_num and kit_ID.startswith('A'):
                    seconds = random.sample(range(60), sec_num)
                else:
                    seconds = [None]
                for s in seconds:
                    if s is not None:
                        image_name = 'clock_%s_%02d_%02d_%02d.jpg' % (kit_ID, h, m, s)
                    else:
                        image_name = 'clock_%s_%02d_%02d.jpg' % (kit_ID, h, m)

                    generator.generate_clock_image(h, m, s, size, os.path.join(i2t_folder, image_name))
                    t2i_generator.generate_clock_image(h, m, s, size, os.path.join(t2i_folder, image_name))
                    #meta data
                    data = create_metadata(h, m, s, size, os.path.join(i2t_folder, image_name))
                    meta_data.append(data)
                    
                    #i2t data
                    label = "[%02d:%02d]" % (h, m)
                    data = {"image": os.path.join(i2t_folder, image_name),
                            "conversations": [{
                                "from": "human",
                                "value": "<image>\nWhat time does the clock in the picture indicate?"},{
                                "from": "gpt",
                                "value": label
                                }]}
                    i2t_data.append(data)
                    
                    #t2i data
                    t2i_prompt = gene_t2i_prompt(h, m, kit_ID)
                    cap = {
                                    "task_type": "t2i",
                                    "instruction": t2i_prompt,
                                    "output_image": os.path.join(t2i_folder, image_name)
                                }
                    t2i_lines.append(json.dumps(cap, ensure_ascii=False)+'\n')
            print('Images of %s-%02d:xx have been generated.' % (kit_ID, h))
        
        with open("annotations.json", "a", encoding='utf-8') as file:
            json.dump(i2t_data, file, ensure_ascii=False, indent=2)
        with open("meta.json", "a", encoding='utf-8') as file:
            json.dump(meta_data, file, ensure_ascii=False, indent=2)
        with open(t2i_file, "w", encoding='utf-8') as f:
            f.writelines(t2i_lines)
    
