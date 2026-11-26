from argparse import ArgumentParser
from getpass import getpass
import hashlib
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def main():
    parser = ArgumentParser(description="解密新材料研发系统的 NMEXP1 导出文件")
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.source.stat().st_size > 10 * 1024 * 1024:
        parser.error("导出文件超过10MB")
    packed = args.source.read_bytes()
    if len(packed) < 50 or not packed.startswith(b"NMEXP1"):
        parser.error("导出格式无效")
    password = getpass("Export password: ")
    key = hashlib.scrypt(password.encode(), salt=packed[6:22], n=2**15, r=8, p=1,
                         dklen=32, maxmem=64 * 1024 * 1024)
    try:
        decrypted = AESGCM(key).decrypt(packed[22:34], packed[34:], b"NMEXP1")
    except InvalidTag:
        parser.error("密码错误或导出文件校验失败")
    with args.destination.open("xb") as output:
        output.write(decrypted)


if __name__ == "__main__":
    main()
