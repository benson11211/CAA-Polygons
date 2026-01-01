import os
import sqlite3
import math

# 設定
SOURCE_FILE = "street.mbtiles"   # 原始 MBTiles 檔
TARGET_PREFIX = "street_"      # 分檔前綴
MAX_FILE_SIZE_MB = 3800        # 每個檔案最大大小（MB）

def create_mbtiles(file_path, metadata):
    """建立新的 MBTiles 檔案，並複製 metadata"""
    conn = sqlite3.connect(file_path)
    conn.execute("""
        CREATE TABLE tiles (
            zoom_level INTEGER,
            tile_column INTEGER,
            tile_row INTEGER,
            tile_data BLOB
        );
    """)
    conn.execute("""
        CREATE TABLE metadata (
            name TEXT,
            value TEXT
        );
    """)
    conn.executemany("INSERT INTO metadata (name, value) VALUES (?, ?)", metadata)
    conn.commit()
    return conn

def split_mbtiles():
    # 開啟原始檔
    src_conn = sqlite3.connect(SOURCE_FILE)
    src_cur = src_conn.cursor()

    # 讀取 metadata
    src_cur.execute("SELECT name, value FROM metadata")
    metadata = src_cur.fetchall()

    # 讀取所有 tiles
    src_cur.execute("SELECT zoom_level, tile_column, tile_row, tile_data FROM tiles")

    file_index = 1
    target_file = f"{TARGET_PREFIX}{file_index}.mbtiles"
    tgt_conn = create_mbtiles(target_file, metadata)
    tgt_cur = tgt_conn.cursor()
    current_size = 0

    for row in src_cur:
        # 估算 tile_data 大小
        tile_size = len(row[3])
        current_size += tile_size

        # 如果超過大小限制，換一個新檔案
        if current_size > MAX_FILE_SIZE_MB * 1024 * 1024:
            tgt_conn.commit()
            tgt_conn.close()
            print(f"已完成檔案: {target_file} ({current_size/1024/1024:.2f} MB)")

            file_index += 1
            target_file = f"{TARGET_PREFIX}{file_index}.mbtiles"
            tgt_conn = create_mbtiles(target_file, metadata)
            tgt_cur = tgt_conn.cursor()
            current_size = tile_size

        # 寫入 tile
        tgt_cur.execute(
            "INSERT INTO tiles (zoom_level, tile_column, tile_row, tile_data) VALUES (?, ?, ?, ?)",
            row
        )

    # 準備收工
    tgt_conn.commit()
    tgt_conn.close()
    src_conn.close()
    print(f"已完成檔案: {target_file} ({current_size/1024/1024:.2f} MB)")
    print("全部分割完成")

if __name__ == "__main__":
    split_mbtiles()
