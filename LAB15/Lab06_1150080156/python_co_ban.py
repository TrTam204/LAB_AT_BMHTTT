ten_bai = "Lab 6 - An toan mang"
cong = 8080
duong_dan = "/admin"

print("Bai thuc hanh:", ten_bai)
print("Cong mac dinh:", cong)

if duong_dan == "/":
    print("Day la trang chu")
elif duong_dan == "/admin":
    print("Day la trang quan tri")
else:
    print("Khong tim thay trang (404)")

danh_sach_cong = [80, 443, 8080]
for so_cong in danh_sach_cong:
    print("Kiem tra cong:", so_cong)


def chao(ten):
    return f"Xin chao, {ten}!"


print(chao("Nguyen Ho Truong Tam"))

thong_tin = {"host": "127.0.0.1", "port": cong, "status": "OK"}
for k, v in thong_tin.items():
    print(f"  {k} = {v}")

try:
    so = int("abc")
except ValueError as e:
    print("Bat ngoai le ValueError:", e)
