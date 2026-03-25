"""
Tạo dữ liệu huấn luyện tổng hợp cho mô hình dự đoán nghề nghiệp.

25 đặc trưng đầu vào:
  Điểm học tập (0-10):
    diem_toan, diem_van, diem_ly, diem_hoa, diem_sinh,
    diem_su, diem_dia, diem_ngoai_ngu, diem_tin_hoc
  Sở thích (1-5):
    so_thich_cong_nghe, so_thich_nghe_thuat, so_thich_xa_hoi,
    so_thich_kinh_doanh, so_thich_khoa_hoc
  Kỹ năng (1-5):
    ky_nang_giao_tiep, ky_nang_lanh_dao, ky_nang_phan_tich,
    ky_nang_sang_tao, ky_nang_ky_thuat
  Tính cách (1-5):
    tinh_cach_huong_ngoai, tinh_cach_to_chuc
  Hoàn cảnh & định hướng (1-5):
    hoat_dong_ngoai_khoa, hoan_canh_kinh_te,
    muc_do_tu_hoc, lam_viec_nhom

4 nhóm ngành nghề (nhãn đầu ra):
  0 – Kĩ thuật – Công nghệ
  1 – Nghệ thuật
  2 – Nghiệp vụ
  3 – Xã hội
"""

import os
import numpy as np
import pandas as pd

FEATURES = [
    "diem_toan", "diem_van", "diem_ly", "diem_hoa", "diem_sinh",
    "diem_su", "diem_dia", "diem_ngoai_ngu", "diem_tin_hoc",
    "so_thich_cong_nghe", "so_thich_nghe_thuat", "so_thich_xa_hoi",
    "so_thich_kinh_doanh", "so_thich_khoa_hoc",
    "ky_nang_giao_tiep", "ky_nang_lanh_dao", "ky_nang_phan_tich",
    "ky_nang_sang_tao", "ky_nang_ky_thuat",
    "tinh_cach_huong_ngoai", "tinh_cach_to_chuc",
    "hoat_dong_ngoai_khoa", "hoan_canh_kinh_te",
    "muc_do_tu_hoc", "lam_viec_nhom",
]

CAREER_GROUPS = {
    0: "Kĩ thuật - Công nghệ",
    1: "Nghệ thuật",
    2: "Nghiệp vụ",
    3: "Xã hội",
}

SAMPLES_PER_CLASS = 600
RANDOM_SEED = 42


def _clip_score(arr, lo=0.0, hi=10.0):
    return np.clip(arr, lo, hi).round(1)


def _clip_scale(arr, lo=1, hi=5):
    return np.clip(np.round(arr).astype(int), lo, hi)


def _normal(rng, mean, std, size):
    return rng.normal(mean, std, size)


def _generate_class(rng, label: int, n: int) -> pd.DataFrame:
    """Sinh n mẫu cho nhóm ngành *label*."""

    rows = {}

    if label == 0:  # Kĩ thuật – Công nghệ
        rows["diem_toan"]       = _clip_score(_normal(rng, 8.2, 0.9, n))
        rows["diem_van"]        = _clip_score(_normal(rng, 6.5, 1.0, n))
        rows["diem_ly"]         = _clip_score(_normal(rng, 8.0, 0.9, n))
        rows["diem_hoa"]        = _clip_score(_normal(rng, 7.5, 1.0, n))
        rows["diem_sinh"]       = _clip_score(_normal(rng, 6.8, 1.1, n))
        rows["diem_su"]         = _clip_score(_normal(rng, 6.0, 1.2, n))
        rows["diem_dia"]        = _clip_score(_normal(rng, 6.2, 1.2, n))
        rows["diem_ngoai_ngu"]  = _clip_score(_normal(rng, 7.0, 1.1, n))
        rows["diem_tin_hoc"]    = _clip_score(_normal(rng, 8.5, 0.8, n))

        rows["so_thich_cong_nghe"]  = _clip_scale(_normal(rng, 4.3, 0.7, n))
        rows["so_thich_nghe_thuat"] = _clip_scale(_normal(rng, 1.8, 0.8, n))
        rows["so_thich_xa_hoi"]     = _clip_scale(_normal(rng, 2.2, 0.9, n))
        rows["so_thich_kinh_doanh"] = _clip_scale(_normal(rng, 2.4, 0.9, n))
        rows["so_thich_khoa_hoc"]   = _clip_scale(_normal(rng, 4.2, 0.7, n))

        rows["ky_nang_giao_tiep"]  = _clip_scale(_normal(rng, 2.8, 0.9, n))
        rows["ky_nang_lanh_dao"]   = _clip_scale(_normal(rng, 2.7, 0.9, n))
        rows["ky_nang_phan_tich"]  = _clip_scale(_normal(rng, 4.3, 0.7, n))
        rows["ky_nang_sang_tao"]   = _clip_scale(_normal(rng, 3.2, 0.9, n))
        rows["ky_nang_ky_thuat"]   = _clip_scale(_normal(rng, 4.4, 0.6, n))

        rows["tinh_cach_huong_ngoai"] = _clip_scale(_normal(rng, 2.5, 0.9, n))
        rows["tinh_cach_to_chuc"]     = _clip_scale(_normal(rng, 3.8, 0.8, n))

        rows["hoat_dong_ngoai_khoa"] = _clip_scale(_normal(rng, 2.8, 1.0, n))
        rows["hoan_canh_kinh_te"]    = _clip_scale(_normal(rng, 3.1, 1.0, n))
        rows["muc_do_tu_hoc"]        = _clip_scale(_normal(rng, 4.2, 0.7, n))
        rows["lam_viec_nhom"]        = _clip_scale(_normal(rng, 3.2, 0.9, n))

    elif label == 1:  # Nghệ thuật
        rows["diem_toan"]       = _clip_score(_normal(rng, 6.0, 1.2, n))
        rows["diem_van"]        = _clip_score(_normal(rng, 8.3, 0.8, n))
        rows["diem_ly"]         = _clip_score(_normal(rng, 5.5, 1.2, n))
        rows["diem_hoa"]        = _clip_score(_normal(rng, 5.8, 1.2, n))
        rows["diem_sinh"]       = _clip_score(_normal(rng, 6.2, 1.1, n))
        rows["diem_su"]         = _clip_score(_normal(rng, 7.0, 1.1, n))
        rows["diem_dia"]        = _clip_score(_normal(rng, 6.8, 1.1, n))
        rows["diem_ngoai_ngu"]  = _clip_score(_normal(rng, 7.2, 1.1, n))
        rows["diem_tin_hoc"]    = _clip_score(_normal(rng, 5.5, 1.2, n))

        rows["so_thich_cong_nghe"]  = _clip_scale(_normal(rng, 1.8, 0.8, n))
        rows["so_thich_nghe_thuat"] = _clip_scale(_normal(rng, 4.6, 0.6, n))
        rows["so_thich_xa_hoi"]     = _clip_scale(_normal(rng, 3.2, 0.9, n))
        rows["so_thich_kinh_doanh"] = _clip_scale(_normal(rng, 2.0, 0.9, n))
        rows["so_thich_khoa_hoc"]   = _clip_scale(_normal(rng, 2.2, 0.9, n))

        rows["ky_nang_giao_tiep"]  = _clip_scale(_normal(rng, 3.8, 0.8, n))
        rows["ky_nang_lanh_dao"]   = _clip_scale(_normal(rng, 2.8, 0.9, n))
        rows["ky_nang_phan_tich"]  = _clip_scale(_normal(rng, 2.8, 0.9, n))
        rows["ky_nang_sang_tao"]   = _clip_scale(_normal(rng, 4.6, 0.5, n))
        rows["ky_nang_ky_thuat"]   = _clip_scale(_normal(rng, 2.0, 0.8, n))

        rows["tinh_cach_huong_ngoai"] = _clip_scale(_normal(rng, 3.5, 1.0, n))
        rows["tinh_cach_to_chuc"]     = _clip_scale(_normal(rng, 2.8, 1.0, n))

        rows["hoat_dong_ngoai_khoa"] = _clip_scale(_normal(rng, 3.8, 0.8, n))
        rows["hoan_canh_kinh_te"]    = _clip_scale(_normal(rng, 3.0, 1.0, n))
        rows["muc_do_tu_hoc"]        = _clip_scale(_normal(rng, 3.5, 0.9, n))
        rows["lam_viec_nhom"]        = _clip_scale(_normal(rng, 3.2, 0.9, n))

    elif label == 2:  # Nghiệp vụ
        rows["diem_toan"]       = _clip_score(_normal(rng, 7.2, 1.0, n))
        rows["diem_van"]        = _clip_score(_normal(rng, 7.5, 0.9, n))
        rows["diem_ly"]         = _clip_score(_normal(rng, 6.5, 1.1, n))
        rows["diem_hoa"]        = _clip_score(_normal(rng, 6.0, 1.2, n))
        rows["diem_sinh"]       = _clip_score(_normal(rng, 6.5, 1.1, n))
        rows["diem_su"]         = _clip_score(_normal(rng, 6.8, 1.1, n))
        rows["diem_dia"]        = _clip_score(_normal(rng, 6.5, 1.1, n))
        rows["diem_ngoai_ngu"]  = _clip_score(_normal(rng, 8.0, 0.9, n))
        rows["diem_tin_hoc"]    = _clip_score(_normal(rng, 6.8, 1.1, n))

        rows["so_thich_cong_nghe"]  = _clip_scale(_normal(rng, 2.5, 0.9, n))
        rows["so_thich_nghe_thuat"] = _clip_scale(_normal(rng, 2.2, 0.9, n))
        rows["so_thich_xa_hoi"]     = _clip_scale(_normal(rng, 3.5, 0.8, n))
        rows["so_thich_kinh_doanh"] = _clip_scale(_normal(rng, 4.5, 0.6, n))
        rows["so_thich_khoa_hoc"]   = _clip_scale(_normal(rng, 2.5, 0.9, n))

        rows["ky_nang_giao_tiep"]  = _clip_scale(_normal(rng, 4.4, 0.6, n))
        rows["ky_nang_lanh_dao"]   = _clip_scale(_normal(rng, 4.2, 0.7, n))
        rows["ky_nang_phan_tich"]  = _clip_scale(_normal(rng, 3.5, 0.8, n))
        rows["ky_nang_sang_tao"]   = _clip_scale(_normal(rng, 3.2, 0.9, n))
        rows["ky_nang_ky_thuat"]   = _clip_scale(_normal(rng, 2.5, 0.9, n))

        rows["tinh_cach_huong_ngoai"] = _clip_scale(_normal(rng, 4.2, 0.7, n))
        rows["tinh_cach_to_chuc"]     = _clip_scale(_normal(rng, 4.3, 0.7, n))

        rows["hoat_dong_ngoai_khoa"] = _clip_scale(_normal(rng, 3.8, 0.8, n))
        rows["hoan_canh_kinh_te"]    = _clip_scale(_normal(rng, 3.5, 1.0, n))
        rows["muc_do_tu_hoc"]        = _clip_scale(_normal(rng, 3.5, 0.9, n))
        rows["lam_viec_nhom"]        = _clip_scale(_normal(rng, 4.4, 0.6, n))

    else:  # label == 3 – Xã hội
        rows["diem_toan"]       = _clip_score(_normal(rng, 6.3, 1.1, n))
        rows["diem_van"]        = _clip_score(_normal(rng, 8.0, 0.9, n))
        rows["diem_ly"]         = _clip_score(_normal(rng, 5.8, 1.2, n))
        rows["diem_hoa"]        = _clip_score(_normal(rng, 5.5, 1.2, n))
        rows["diem_sinh"]       = _clip_score(_normal(rng, 6.8, 1.0, n))
        rows["diem_su"]         = _clip_score(_normal(rng, 8.2, 0.8, n))
        rows["diem_dia"]        = _clip_score(_normal(rng, 8.0, 0.9, n))
        rows["diem_ngoai_ngu"]  = _clip_score(_normal(rng, 7.5, 1.0, n))
        rows["diem_tin_hoc"]    = _clip_score(_normal(rng, 5.8, 1.2, n))

        rows["so_thich_cong_nghe"]  = _clip_scale(_normal(rng, 1.9, 0.8, n))
        rows["so_thich_nghe_thuat"] = _clip_scale(_normal(rng, 3.0, 0.9, n))
        rows["so_thich_xa_hoi"]     = _clip_scale(_normal(rng, 4.5, 0.6, n))
        rows["so_thich_kinh_doanh"] = _clip_scale(_normal(rng, 2.5, 0.9, n))
        rows["so_thich_khoa_hoc"]   = _clip_scale(_normal(rng, 2.8, 0.9, n))

        rows["ky_nang_giao_tiep"]  = _clip_scale(_normal(rng, 4.3, 0.7, n))
        rows["ky_nang_lanh_dao"]   = _clip_scale(_normal(rng, 3.5, 0.8, n))
        rows["ky_nang_phan_tich"]  = _clip_scale(_normal(rng, 3.0, 0.9, n))
        rows["ky_nang_sang_tao"]   = _clip_scale(_normal(rng, 3.0, 0.9, n))
        rows["ky_nang_ky_thuat"]   = _clip_scale(_normal(rng, 1.9, 0.8, n))

        rows["tinh_cach_huong_ngoai"] = _clip_scale(_normal(rng, 4.2, 0.7, n))
        rows["tinh_cach_to_chuc"]     = _clip_scale(_normal(rng, 3.5, 0.9, n))

        rows["hoat_dong_ngoai_khoa"] = _clip_scale(_normal(rng, 4.3, 0.7, n))
        rows["hoan_canh_kinh_te"]    = _clip_scale(_normal(rng, 3.0, 1.0, n))
        rows["muc_do_tu_hoc"]        = _clip_scale(_normal(rng, 3.2, 0.9, n))
        rows["lam_viec_nhom"]        = _clip_scale(_normal(rng, 4.0, 0.8, n))

    df = pd.DataFrame(rows, columns=FEATURES)
    df["career_group"] = label
    return df


def generate_dataset(n_per_class: int = SAMPLES_PER_CLASS, seed: int = RANDOM_SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    frames = [_generate_class(rng, label, n_per_class) for label in CAREER_GROUPS]
    dataset = pd.concat(frames, ignore_index=True)
    dataset = dataset.sample(frac=1, random_state=seed).reset_index(drop=True)
    return dataset


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    df = generate_dataset()
    out_path = os.path.join("data", "training_data.csv")
    df.to_csv(out_path, index=False)
    print(f"Đã tạo {len(df)} mẫu dữ liệu → {out_path}")
    print(df["career_group"].value_counts().sort_index())
