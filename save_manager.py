import json
import os

SAVE_FILE = "texas_poker_save.json"

def get_save_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), SAVE_FILE)

def save_game(num_players, player_chips, ai_chips_dict):
    save_data = {
        "num_players": num_players,
        "human_player_chips": player_chips,
        "ai_players": ai_chips_dict
    }
    
    try:
        with open(get_save_path(), 'w', encoding='utf-8') as f:
            json.dump(save_data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"保存失败: {e}")
        return False

def load_game():
    path = get_save_path()
    if not os.path.exists(path):
        return None
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"读取存档失败: {e}")
        return None

def has_saved_game():
    return os.path.exists(get_save_path())

def delete_save():
    path = get_save_path()
    if os.path.exists(path):
        os.remove(path)
