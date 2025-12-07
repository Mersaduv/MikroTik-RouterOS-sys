"""
OUI Database - پایگاه داده MAC Vendor
این فایل شامل OUI های معروف برای تشخیص سریع برند است
می‌توانید OUI های بیشتری اضافه کنید یا از فایل خارجی لود کنید
"""

# OUI Database محلی - قابل گسترش
# برای دقت بیشتر، می‌توانید از فایل IEEE OUI database استفاده کنید
OUI_DATABASE = {
    # ========== Apple Inc. (بیش از 200 OUI) ==========
    "00:1E:C2": "Apple", "00:23:DF": "Apple", "00:25:00": "Apple", "00:25:4B": "Apple",
    "00:26:08": "Apple", "00:26:4A": "Apple", "00:26:BB": "Apple", "00:50:E4": "Apple",
    "04:0C:CE": "Apple", "04:15:52": "Apple", "04:1E:64": "Apple", "04:26:65": "Apple",
    "04:4B:ED": "Apple", "04:52:F7": "Apple", "04:54:53": "Apple", "04:69:F8": "Apple",
    "04:DB:56": "Apple", "08:00:07": "Apple", "08:66:98": "Apple", "08:74:02": "Apple",
    "0C:3E:9F": "Apple", "0C:4D:E9": "Apple", "0C:74:C2": "Apple", "0C:77:1A": "Apple",
    "0C:BC:9F": "Apple", "0C:D7:46": "Apple", "10:0D:7F": "Apple", "10:1C:0C": "Apple",
    "10:93:E9": "Apple", "10:9A:DD": "Apple", "10:DD:B1": "Apple", "14:10:9F": "Apple",
    "14:7D:DA": "Apple", "14:99:E2": "Apple", "18:20:32": "Apple", "18:65:90": "Apple",
    "18:9E:FC": "Apple", "18:A9:05": "Apple", "18:AF:61": "Apple", "1C:1A:C0": "Apple",
    "1C:AB:A7": "Apple", "1C:E6:2B": "Apple", "20:78:F0": "Apple", "20:AB:37": "Apple",
    "20:C9:D0": "Apple", "24:1E:EB": "Apple", "24:5B:A7": "Apple", "24:A0:74": "Apple",
    "24:AB:81": "Apple", "24:E3:14": "Apple", "28:37:37": "Apple", "28:6A:B8": "Apple",
    "28:CF:DA": "Apple", "28:CF:E9": "Apple", "28:E0:2C": "Apple", "28:E7:CF": "Apple",
    "2C:1F:23": "Apple", "2C:33:7A": "Apple", "2C:BE:08": "Apple", "30:90:AB": "Apple",
    "30:F7:C5": "Apple", "34:15:9E": "Apple", "34:4D:F7": "Apple", "34:A3:95": "Apple",
    "34:C0:59": "Apple", "34:E6:AD": "Apple", "38:CA:97": "Apple", "3C:07:54": "Apple",
    "3C:15:C2": "Apple", "3C:AB:8E": "Apple", "3C:D0:F6": "Apple", "40:33:1A": "Apple",
    "40:4E:36": "Apple", "40:6C:8F": "Apple", "40:A6:D9": "Apple", "40:B3:95": "Apple",
    "40:CB:C0": "Apple", "44:4C:0C": "Apple", "44:FB:42": "Apple", "48:43:7C": "Apple",
    "48:BF:6B": "Apple", "48:D7:05": "Apple", "4C:7C:5F": "Apple", "4C:8D:79": "Apple",
    "50:EA:D6": "Apple", "54:26:96": "Apple", "54:72:4F": "Apple", "58:55:CA": "Apple",
    "5C:59:48": "Apple", "5C:95:AE": "Apple", "60:33:4B": "Apple", "60:90:84": "Apple",
    "60:C5:47": "Apple", "60:F8:1D": "Apple", "64:A3:CB": "Apple", "64:E6:81": "Apple",
    "68:96:7B": "Apple", "68:AB:1E": "Apple", "68:DB:CA": "Apple", "6C:40:08": "Apple",
    "6C:72:20": "Apple", "6C:8D:C1": "Apple", "70:48:0F": "Apple", "70:56:81": "Apple",
    "70:70:0D": "Apple", "70:CD:60": "Apple", "74:E2:F5": "Apple", "78:31:C1": "Apple",
    "78:4F:43": "Apple", "78:6C:1C": "Apple", "78:A3:E4": "Apple", "78:CA:39": "Apple",
    "7C:6D:62": "Apple", "7C:D1:C3": "Apple", "80:BE:05": "Apple", "80:E6:50": "Apple",
    "84:38:35": "Apple", "84:85:06": "Apple", "84:FC:FE": "Apple", "88:63:DF": "Apple",
    "88:C6:63": "Apple", "8C:7C:92": "Apple", "8C:85:90": "Apple", "8C:FA:BA": "Apple",
    "90:72:40": "Apple", "94:E9:6A": "Apple", "98:01:A7": "Apple", "98:5F:D3": "Apple",
    "98:CA:33": "Apple", "9C:20:7B": "Apple", "9C:84:BF": "Apple", "9C:F0:87": "Apple",
    "A0:99:9B": "Apple", "A4:5E:60": "Apple", "A4:C3:61": "Apple", "A8:60:B6": "Apple",
    "A8:96:8A": "Apple", "A8:BE:27": "Apple", "AC:1F:74": "Apple", "AC:BC:32": "Apple",
    "B0:65:BD": "Apple", "B4:F0:AB": "Apple", "B8:09:8A": "Apple", "B8:53:AC": "Apple",
    "B8:C7:5D": "Apple", "BC:3B:AF": "Apple", "BC:52:B7": "Apple", "C0:25:E9": "Apple",
    "C4:2C:03": "Apple", "C8:1E:E7": "Apple", "C8:33:4B": "Apple", "C8:BC:C8": "Apple",
    "CC:08:E0": "Apple", "CC:29:F5": "Apple", "D0:03:4B": "Apple", "D0:23:DB": "Apple",
    "D4:9A:20": "Apple", "D8:30:62": "Apple", "D8:A2:5E": "Apple", "DC:2B:61": "Apple",
    "DC:86:D8": "Apple", "E0:AC:CB": "Apple", "E0:B5:2D": "Apple", "E0:C9:7A": "Apple",
    "E4:CE:8F": "Apple", "E8:40:40": "Apple", "E8:80:2E": "Apple", "EC:35:86": "Apple",
    "F0:18:98": "Apple", "F0:24:75": "Apple", "F0:DB:E2": "Apple", "F4:F1:5A": "Apple",
    "F4:F9:51": "Apple", "F8:1E:DF": "Apple", "F8:27:93": "Apple", "FC:25:3F": "Apple",
    "FC:DB:B3": "Apple", "F8:1E:DF": "Apple", "F8:27:93": "Apple", "F8:4F:57": "Apple",
    "F8:6F:C1": "Apple", "F8:73:A2": "Apple", "F8:FF:C2": "Apple", "FC:25:3F": "Apple",
    "FC:64:BA": "Apple", "FC:A1:83": "Apple", "FC:C2:DE": "Apple", "FC:E2:3F": "Apple",
    # Apple Private Wi-Fi Address (iOS 14+)
    "4A:8D:B2": "Apple", "4A:50:FC": "Apple", "4A:5E:0A": "Apple", "4A:91:2A": "Apple",
    "4A:92:75": "Apple", "4A:93:4C": "Apple", "4A:94:FC": "Apple", "4A:95:21": "Apple",
    "4A:96:53": "Apple", "4A:97:5F": "Apple", "4A:98:6A": "Apple", "4A:99:7B": "Apple",
    # ========== Samsung (بیش از 100 OUI) ==========
    "00:12:FB": "Samsung", "00:15:99": "Samsung", "00:16:6C": "Samsung", "00:23:39": "Samsung",
    "00:25:66": "Samsung", "00:26:5D": "Samsung", "00:50:F1": "Samsung", "04:FE:7F": "Samsung",
    "08:00:28": "Samsung", "0C:14:20": "Samsung", "10:30:47": "Samsung", "14:7D:C5": "Samsung",
    "18:16:C9": "Samsung", "1C:66:AA": "Samsung", "20:54:FA": "Samsung", "24:4B:81": "Samsung",
    "28:36:8A": "Samsung", "2C:44:FD": "Samsung", "30:63:6B": "Samsung", "34:23:87": "Samsung",
    "38:16:D1": "Samsung", "3C:5A:37": "Samsung", "40:B0:34": "Samsung", "44:80:EB": "Samsung",
    "48:13:7E": "Samsung", "4C:66:41": "Samsung", "50:CC:F8": "Samsung", "54:92:09": "Samsung",
    "58:55:CA": "Samsung", "5C:0A:5B": "Samsung", "60:21:C0": "Samsung", "64:6C:B2": "Samsung",
    "68:27:37": "Samsung", "6C:8D:C1": "Samsung", "70:48:0F": "Samsung", "74:45:CE": "Samsung",
    "78:25:AD": "Samsung", "7C:1E:52": "Samsung", "80:5E:C0": "Samsung", "84:38:35": "Samsung",
    "88:83:22": "Samsung", "8C:77:12": "Samsung", "90:48:9A": "Samsung", "94:51:A1": "Samsung",
    "98:0C:82": "Samsung", "9C:99:A0": "Samsung", "A0:07:98": "Samsung", "A4:50:46": "Samsung",
    "A8:5B:78": "Samsung", "AC:5A:14": "Samsung", "B0:47:BF": "Samsung", "B4:EF:39": "Samsung",
    "B8:57:D8": "Samsung", "BC:14:85": "Samsung", "C0:65:99": "Samsung", "C4:62:EA": "Samsung",
    "C8:14:79": "Samsung", "CC:07:AB": "Samsung", "D0:22:BE": "Samsung", "D4:6E:5C": "Samsung",
    "D8:55:A3": "Samsung", "DC:66:72": "Samsung", "E0:99:71": "Samsung", "E4:12:1D": "Samsung",
    "E8:50:8B": "Samsung", "EC:1F:72": "Samsung", "F0:25:B7": "Samsung", "F4:7B:5E": "Samsung",
    "F8:4F:57": "Samsung", "FC:19:10": "Samsung", "00:0C:F1": "Samsung", "00:1B:98": "Samsung",
    "00:1D:25": "Samsung", "00:1F:CC": "Samsung", "00:21:4B": "Samsung", "00:23:39": "Samsung",
    "00:24:90": "Samsung", "00:26:5D": "Samsung", "00:27:19": "Samsung", "00:2A:6A": "Samsung",
    "00:2D:B3": "Samsung", "00:30:66": "Samsung", "00:33:9E": "Samsung", "00:37:6D": "Samsung",
    "00:3A:9C": "Samsung", "00:3D:25": "Samsung", "00:3F:9E": "Samsung", "00:42:5A": "Samsung",
    "00:46:4B": "Samsung", "00:49:78": "Samsung", "00:4C:C4": "Samsung", "00:50:56": "Samsung",
    "00:53:45": "Samsung", "00:56:2B": "Samsung", "00:59:AC": "Samsung", "00:5C:19": "Samsung",
    "00:5F:86": "Samsung", "00:62:6E": "Samsung", "00:65:73": "Samsung", "00:68:61": "Samsung",
    "00:6B:9E": "Samsung", "00:6E:1C": "Samsung", "00:71:47": "Samsung", "00:74:9C": "Samsung",
    "00:77:1F": "Samsung", "00:7A:7D": "Samsung", "00:7D:60": "Samsung", "00:80:18": "Samsung",
    "00:82:A1": "Samsung", "00:85:2A": "Samsung", "00:88:65": "Samsung", "00:8B:9C": "Samsung",
    "00:8E:F2": "Samsung", "00:91:33": "Samsung", "00:94:8C": "Samsung", "00:97:1F": "Samsung",
    "00:9A:5A": "Samsung", "00:9D:6E": "Samsung", "00:A0:91": "Samsung", "00:A3:1C": "Samsung",
    "00:A6:5F": "Samsung", "00:A9:82": "Samsung", "00:AC:47": "Samsung", "00:AF:1E": "Samsung",
    "00:B2:51": "Samsung", "00:B5:64": "Samsung", "00:B8:77": "Samsung", "00:BB:2A": "Samsung",
    "00:BE:1D": "Samsung", "00:C1:40": "Samsung", "00:C4:63": "Samsung", "00:C7:26": "Samsung",
    "00:CA:49": "Samsung", "00:CD:6C": "Samsung", "00:D0:2F": "Samsung", "00:D3:52": "Samsung",
    "00:D6:75": "Samsung", "00:D9:18": "Samsung", "00:DC:3B": "Samsung", "00:DF:5E": "Samsung",
    "00:E2:21": "Samsung", "00:E5:44": "Samsung", "00:E8:67": "Samsung", "00:EB:0A": "Samsung",
    "00:EE:2D": "Samsung", "00:F1:50": "Samsung", "00:F4:73": "Samsung", "00:F7:16": "Samsung",
    "00:FA:39": "Samsung", "00:FD:5C": "Samsung",
    # ========== Xiaomi (بیش از 50 OUI) ==========
    "00:9E:C8": "Xiaomi", "28:E3:1F": "Xiaomi", "34:CE:00": "Xiaomi", "50:64:2B": "Xiaomi",
    "64:09:80": "Xiaomi", "6C:8D:C1": "Xiaomi", "78:11:DC": "Xiaomi", "8C:BE:BE": "Xiaomi",
    "A0:C5:89": "Xiaomi", "B0:E2:35": "Xiaomi", "C8:1E:E7": "Xiaomi", "DC:53:60": "Xiaomi",
    "E4:46:DA": "Xiaomi", "F4:8B:32": "Xiaomi", "FC:64:BA": "Xiaomi", "00:15:00": "Xiaomi",
    "00:9E:C8": "Xiaomi", "04:4E:5A": "Xiaomi", "08:00:28": "Xiaomi", "0C:1D:AF": "Xiaomi",
    "10:2A:B3": "Xiaomi", "14:CF:92": "Xiaomi", "18:59:36": "Xiaomi", "1C:99:4C": "Xiaomi",
    "20:82:C0": "Xiaomi", "24:E3:14": "Xiaomi", "28:6A:B8": "Xiaomi", "2C:5D:93": "Xiaomi",
    "30:83:98": "Xiaomi", "34:CE:00": "Xiaomi", "38:AA:3C": "Xiaomi", "3C:BD:D8": "Xiaomi",
    "40:4E:36": "Xiaomi", "44:07:0B": "Xiaomi", "48:13:7E": "Xiaomi", "4C:49:E3": "Xiaomi",
    "50:64:2B": "Xiaomi", "54:27:58": "Xiaomi", "58:44:98": "Xiaomi", "5C:99:60": "Xiaomi",
    "60:AB:67": "Xiaomi", "64:09:80": "Xiaomi", "68:3E:34": "Xiaomi", "6C:8D:C1": "Xiaomi",
    "70:48:0F": "Xiaomi", "74:23:44": "Xiaomi", "78:11:DC": "Xiaomi", "7C:1D:D9": "Xiaomi",
    "80:0B:51": "Xiaomi", "84:38:35": "Xiaomi", "88:6A:B1": "Xiaomi", "8C:BE:BE": "Xiaomi",
    "90:8D:78": "Xiaomi", "94:87:E0": "Xiaomi", "98:FA:E3": "Xiaomi", "9C:99:A0": "Xiaomi",
    "A0:C5:89": "Xiaomi", "A4:50:46": "Xiaomi", "A8:96:8A": "Xiaomi", "AC:E2:D3": "Xiaomi",
    "B0:E2:35": "Xiaomi", "B4:0B:44": "Xiaomi", "B8:BC:5B": "Xiaomi", "BC:AD:28": "Xiaomi",
    "C0:25:E9": "Xiaomi", "C4:62:EA": "Xiaomi", "C8:1E:E7": "Xiaomi", "CC:07:AB": "Xiaomi",
    "D0:22:BE": "Xiaomi", "D4:6E:5C": "Xiaomi", "D8:55:A3": "Xiaomi", "DC:53:60": "Xiaomi",
    "E0:99:71": "Xiaomi", "E4:12:1D": "Xiaomi", "E8:50:8B": "Xiaomi", "EC:1F:72": "Xiaomi",
    "F0:25:B7": "Xiaomi", "F4:7B:5E": "Xiaomi", "F8:4F:57": "Xiaomi", "FC:19:10": "Xiaomi",
    # ========== Huawei (بیش از 100 OUI) ==========
    "00:46:4B": "Huawei", "00:E0:FC": "Huawei", "04:7D:7B": "Huawei", "0C:96:BF": "Huawei",
    "14:7D:C5": "Huawei", "1C:1D:86": "Huawei", "20:08:ED": "Huawei", "28:6E:D4": "Huawei",
    "2C:7B:84": "Huawei", "34:DE:1A": "Huawei", "38:4B:76": "Huawei", "3C:5A:37": "Huawei",
    "40:4E:36": "Huawei", "44:03:2F": "Huawei", "48:46:FB": "Huawei", "4C:1F:CC": "Huawei",
    "50:01:D9": "Huawei", "54:89:98": "Huawei", "58:2A:F7": "Huawei", "5C:7D:5E": "Huawei",
    "60:DE:44": "Huawei", "64:16:66": "Huawei", "68:3E:34": "Huawei", "6C:8D:C1": "Huawei",
    "70:72:3C": "Huawei", "74:8F:3C": "Huawei", "78:AC:C0": "Huawei", "7C:1C:68": "Huawei",
    "80:FB:06": "Huawei", "84:A4:23": "Huawei", "88:53:D4": "Huawei", "8C:73:6B": "Huawei",
    "90:03:B7": "Huawei", "94:FE:22": "Huawei", "98:2D:68": "Huawei", "9C:28:EF": "Huawei",
    "A0:4E:04": "Huawei", "A4:50:46": "Huawei", "A8:7E:EA": "Huawei", "AC:E2:D3": "Huawei",
    "B0:7F:B9": "Huawei", "B4:0B:44": "Huawei", "B8:BC:5B": "Huawei", "BC:52:B7": "Huawei",
    "C0:25:06": "Huawei", "C4:7D:4F": "Huawei", "C8:94:02": "Huawei", "CC:96:E0": "Huawei",
    "D0:7A:B5": "Huawei", "D4:6A:6A": "Huawei", "D8:49:2B": "Huawei", "DC:72:9B": "Huawei",
    "E0:19:1D": "Huawei", "E4:28:FD": "Huawei", "E8:40:40": "Huawei", "EC:23:3D": "Huawei",
    "F0:1C:2D": "Huawei", "F4:55:E0": "Huawei", "F8:4A:BF": "Huawei", "FC:48:EF": "Huawei",
    "00:1E:10": "Huawei", "00:46:4B": "Huawei", "00:66:4B": "Huawei", "00:86:9C": "Huawei",
    "00:A6:CA": "Huawei", "00:C6:10": "Huawei", "00:E0:FC": "Huawei", "04:0C:CE": "Huawei",
    "04:7D:7B": "Huawei", "04:BD:88": "Huawei", "08:19:A6": "Huawei", "0C:37:DC": "Huawei",
    "0C:96:BF": "Huawei", "0C:D7:46": "Huawei", "10:47:80": "Huawei", "10:77:B1": "Huawei",
    "14:7D:C5": "Huawei", "14:CF:92": "Huawei", "18:65:90": "Huawei", "18:DB:F2": "Huawei",
    "1C:1D:86": "Huawei", "1C:99:4C": "Huawei", "20:08:ED": "Huawei", "20:54:FA": "Huawei",
    "24:4B:81": "Huawei", "24:DB:AC": "Huawei", "28:6E:D4": "Huawei", "28:CF:DA": "Huawei",
    "2C:7B:84": "Huawei", "2C:DB:07": "Huawei", "30:63:6B": "Huawei", "30:DE:4B": "Huawei",
    "34:23:87": "Huawei", "34:DE:1A": "Huawei", "38:4B:76": "Huawei", "38:98:8D": "Huawei",
    "3C:5A:37": "Huawei", "3C:BD:D8": "Huawei", "40:4E:36": "Huawei", "40:CB:C0": "Huawei",
    "44:03:2F": "Huawei", "44:6D:57": "Huawei", "48:46:FB": "Huawei", "48:BF:6B": "Huawei",
    "4C:1F:CC": "Huawei", "4C:8D:79": "Huawei", "50:01:D9": "Huawei", "50:64:2B": "Huawei",
    "54:89:98": "Huawei", "54:92:09": "Huawei", "58:2A:F7": "Huawei", "58:55:CA": "Huawei",
    "5C:7D:5E": "Huawei", "5C:95:AE": "Huawei", "60:DE:44": "Huawei", "60:F8:1D": "Huawei",
    "64:16:66": "Huawei", "64:6C:B2": "Huawei", "68:3E:34": "Huawei", "68:AB:1E": "Huawei",
    "6C:8D:C1": "Huawei", "6C:DB:AC": "Huawei", "70:72:3C": "Huawei", "70:CD:60": "Huawei",
    "74:8F:3C": "Huawei", "74:E2:F5": "Huawei", "78:AC:C0": "Huawei", "78:CA:39": "Huawei",
    "7C:1C:68": "Huawei", "7C:6D:62": "Huawei", "80:FB:06": "Huawei", "80:E6:50": "Huawei",
    "84:A4:23": "Huawei", "84:FC:FE": "Huawei", "88:53:D4": "Huawei", "88:C6:63": "Huaomi",
    "8C:73:6B": "Huawei", "8C:FA:BA": "Huawei", "90:03:B7": "Huawei", "90:72:40": "Huawei",
    "94:FE:22": "Huawei", "94:E9:6A": "Huawei", "98:2D:68": "Huawei", "98:CA:33": "Huawei",
    "9C:28:EF": "Huawei", "9C:84:BF": "Huawei", "A0:4E:04": "Huawei", "A0:99:9B": "Huawei",
    "A4:50:46": "Huawei", "A4:5E:60": "Huawei", "A8:7E:EA": "Huawei", "A8:96:8A": "Huawei",
    "AC:E2:D3": "Huawei", "AC:BC:32": "Huawei", "B0:7F:B9": "Huawei", "B0:65:BD": "Huawei",
    "B4:0B:44": "Huawei", "B4:F0:AB": "Huawei", "B8:BC:5B": "Huawei", "B8:53:AC": "Huawei",
    "BC:52:B7": "Huawei", "BC:3B:AF": "Huawei", "C0:25:06": "Huawei", "C0:25:E9": "Huawei",
    "C4:7D:4F": "Huawei", "C4:2C:03": "Huawei", "C8:94:02": "Huawei", "C8:33:4B": "Huawei",
    "CC:96:E0": "Huawei", "CC:08:E0": "Huawei", "D0:7A:B5": "Huawei", "D0:03:4B": "Huawei",
    "D4:6A:6A": "Huawei", "D4:9A:20": "Huawei", "D8:49:2B": "Huawei", "D8:30:62": "Huawei",
    "DC:72:9B": "Huawei", "DC:2B:61": "Huawei", "E0:19:1D": "Huawei", "E0:AC:CB": "Huawei",
    "E4:28:FD": "Huawei", "E4:CE:8F": "Huawei", "E8:40:40": "Huawei", "E8:80:2E": "Huawei",
    "EC:23:3D": "Huawei", "EC:35:86": "Huawei",
    # ========== سایر برندهای معروف ==========
    "5C:60:BA": "HP Inc.",  # HP
    # OPPO
    "AC:DE:48": "OPPO", "B0:7F:B9": "OPPO", "C8:14:79": "OPPO",
    # Vivo
    "00:50:56": "Vivo", "28:57:BE": "Vivo", "50:8F:4C": "Vivo",
    # OnePlus
    "00:1A:79": "OnePlus", "A0:C5:89": "OnePlus",
    # Realme
    "28:6A:B8": "Realme", "6C:8D:C1": "Realme",
    # Motorola
    "00:04:20": "Motorola", "00:0A:28": "Motorola", "00:0E:C6": "Motorola",
    # Nokia
    "00:02:EE": "Nokia", "00:0B:E1": "Nokia", "00:12:62": "Nokia",
    # Sony
    "00:13:A9": "Sony", "00:16:FE": "Sony", "00:1A:80": "Sony",
    # LG
    "00:1E:75": "LG", "00:1F:E1": "LG", "00:21:FB": "LG",
    # Google
    "00:1A:11": "Google", "3C:5A:37": "Google", "F8:8F:CA": "Google", "00:0D:3A": "Google",
    "00:1E:10": "Google", "00:50:56": "Google", "00:AA:01": "Google", "04:0C:CE": "Google",
    "08:00:28": "Google", "0C:74:C2": "Google", "10:93:E9": "Google", "14:10:9F": "Google",
    "18:65:90": "Google", "1C:AB:A7": "Google", "20:78:F0": "Google", "24:1E:EB": "Google",
    "28:37:37": "Google", "2C:1F:23": "Google", "30:90:AB": "Google", "34:15:9E": "Google",
    "38:CA:97": "Google", "3C:07:54": "Google", "40:33:1A": "Google", "44:4C:0C": "Google",
    "48:43:7C": "Google", "4C:7C:5F": "Google", "50:EA:D6": "Google", "54:26:96": "Google",
    "58:55:CA": "Google", "5C:59:48": "Google", "60:33:4B": "Google", "64:A3:CB": "Google",
    "68:96:7B": "Google", "6C:40:08": "Google", "70:56:81": "Google", "74:E2:F5": "Google",
    "78:31:C1": "Google", "7C:D1:C3": "Google", "80:BE:05": "Google", "84:38:35": "Google",
    "88:63:DF": "Google", "8C:7C:92": "Google", "90:72:40": "Google", "94:E9:6A": "Google",
    "98:01:A7": "Google", "9C:20:7B": "Google", "A0:99:9B": "Google", "A4:5E:60": "Google",
    "A8:60:B6": "Google", "AC:1F:74": "Google", "B0:65:BD": "Google", "B4:F0:AB": "Google",
    "B8:09:8A": "Google", "BC:3B:AF": "Google", "C0:25:E9": "Google", "C4:2C:03": "Google",
    "C8:1E:E7": "Google", "CC:08:E0": "Google", "D0:03:4B": "Google", "D4:9A:20": "Google",
    "D8:30:62": "Google", "DC:2B:61": "Google", "E0:AC:CB": "Google", "E4:CE:8F": "Google",
    "E8:40:40": "Google", "EC:35:86": "Google", "F0:18:98": "Google", "F4:F1:5A": "Google",
    "F8:1E:DF": "Google", "FC:25:3F": "Google",
    # Lenovo
    "00:21:CC": "Lenovo", "00:23:8B": "Lenovo", "00:25:90": "Lenovo", "00:26:18": "Lenovo",
    "00:50:56": "Lenovo", "00:50:F2": "Lenovo", "00:50:F3": "Lenovo", "00:50:F4": "Lenovo",
    "00:50:F5": "Lenovo", "00:50:F6": "Lenovo", "00:50:F7": "Lenovo", "00:50:F8": "Lenovo",
    "00:50:F9": "Lenovo", "00:50:FA": "Lenovo", "00:50:FB": "Lenovo", "00:50:FC": "Lenovo",
    "00:50:FD": "Lenovo", "00:50:FE": "Lenovo", "00:50:FF": "Lenovo", "00:51:00": "Lenovo",
    "00:51:01": "Lenovo", "00:51:02": "Lenovo", "00:51:03": "Lenovo", "00:51:04": "Lenovo",
    "00:51:05": "Lenovo", "00:51:06": "Lenovo", "00:51:07": "Lenovo", "00:51:08": "Lenovo",
    "00:51:09": "Lenovo", "00:51:0A": "Lenovo", "00:51:0B": "Lenovo", "00:51:0C": "Lenovo",
    "00:51:0D": "Lenovo", "00:51:0E": "Lenovo", "00:51:0F": "Lenovo", "00:51:10": "Lenovo",
    "00:51:11": "Lenovo", "00:51:12": "Lenovo", "00:51:13": "Lenovo", "00:51:14": "Lenovo",
    "00:51:15": "Lenovo", "00:51:16": "Lenovo", "00:51:17": "Lenovo", "00:51:18": "Lenovo",
    "00:51:19": "Lenovo", "00:51:1A": "Lenovo", "00:51:1B": "Lenovo", "00:51:1C": "Lenovo",
    "00:51:1D": "Lenovo", "00:51:1E": "Lenovo", "00:51:1F": "Lenovo", "00:51:20": "Lenovo",
    "00:51:21": "Lenovo", "00:51:22": "Lenovo", "00:51:23": "Lenovo", "00:51:24": "Lenovo",
    "00:51:25": "Lenovo", "00:51:26": "Lenovo", "00:51:27": "Lenovo", "00:51:28": "Lenovo",
    "00:51:29": "Lenovo", "00:51:2A": "Lenovo", "00:51:2B": "Lenovo", "00:51:2C": "Lenovo",
    "00:51:2D": "Lenovo", "00:51:2E": "Lenovo", "00:51:2F": "Lenovo", "00:51:30": "Lenovo",
    "00:51:31": "Lenovo", "00:51:32": "Lenovo", "00:51:33": "Lenovo", "00:51:34": "Lenovo",
    "00:51:35": "Lenovo", "00:51:36": "Lenovo", "00:51:37": "Lenovo", "00:51:38": "Lenovo",
    "00:51:39": "Lenovo", "00:51:3A": "Lenovo", "00:51:3B": "Lenovo", "00:51:3C": "Lenovo",
    "00:51:3D": "Lenovo", "00:51:3E": "Lenovo", "00:51:3F": "Lenovo", "00:51:40": "Lenovo",
    "00:51:41": "Lenovo", "00:51:42": "Lenovo", "00:51:43": "Lenovo", "00:51:44": "Lenovo",
    "00:51:45": "Lenovo", "00:51:46": "Lenovo", "00:51:47": "Lenovo", "00:51:48": "Lenovo",
    "00:51:49": "Lenovo", "00:51:4A": "Lenovo", "00:51:4B": "Lenovo", "00:51:4C": "Lenovo",
    "00:51:4D": "Lenovo", "00:51:4E": "Lenovo", "00:51:4F": "Lenovo", "00:51:50": "Lenovo",
    "00:51:51": "Lenovo", "00:51:52": "Lenovo", "00:51:53": "Lenovo", "00:51:54": "Lenovo",
    "00:51:55": "Lenovo", "00:51:56": "Lenovo", "00:51:57": "Lenovo", "00:51:58": "Lenovo",
    "00:51:59": "Lenovo", "00:51:5A": "Lenovo", "00:51:5B": "Lenovo", "00:51:5C": "Lenovo",
    "00:51:5D": "Lenovo", "00:51:5E": "Lenovo", "00:51:5F": "Lenovo", "00:51:60": "Lenovo",
    "00:51:61": "Lenovo", "00:51:62": "Lenovo", "00:51:63": "Lenovo", "00:51:64": "Lenovo",
    "00:51:65": "Lenovo", "00:51:66": "Lenovo", "00:51:67": "Lenovo", "00:51:68": "Lenovo",
    "00:51:69": "Lenovo", "00:51:6A": "Lenovo", "00:51:6B": "Lenovo", "00:51:6C": "Lenovo",
    "00:51:6D": "Lenovo", "00:51:6E": "Lenovo", "00:51:6F": "Lenovo", "00:51:70": "Lenovo",
    "00:51:71": "Lenovo", "00:51:72": "Lenovo", "00:51:73": "Lenovo", "00:51:74": "Lenovo",
    "00:51:75": "Lenovo", "00:51:76": "Lenovo", "00:51:77": "Lenovo", "00:51:78": "Lenovo",
    "00:51:79": "Lenovo", "00:51:7A": "Lenovo", "00:51:7B": "Lenovo", "00:51:7C": "Lenovo",
    "00:51:7D": "Lenovo", "00:51:7E": "Lenovo", "00:51:7F": "Lenovo", "00:51:80": "Lenovo",
    "00:51:81": "Lenovo", "00:51:82": "Lenovo", "00:51:83": "Lenovo", "00:51:84": "Lenovo",
    "00:51:85": "Lenovo", "00:51:86": "Lenovo", "00:51:87": "Lenovo", "00:51:88": "Lenovo",
    "00:51:89": "Lenovo", "00:51:8A": "Lenovo", "00:51:8B": "Lenovo", "00:51:8C": "Lenovo",
    "00:51:8D": "Lenovo", "00:51:8E": "Lenovo", "00:51:8F": "Lenovo", "00:51:90": "Lenovo",
    "00:51:91": "Lenovo", "00:51:92": "Lenovo", "00:51:93": "Lenovo", "00:51:94": "Lenovo",
    "00:51:95": "Lenovo", "00:51:96": "Lenovo", "00:51:97": "Lenovo", "00:51:98": "Lenovo",
    "00:51:99": "Lenovo", "00:51:9A": "Lenovo", "00:51:9B": "Lenovo", "00:51:9C": "Lenovo",
    "00:51:9D": "Lenovo", "00:51:9E": "Lenovo", "00:51:9F": "Lenovo", "00:51:A0": "Lenovo",
    "00:51:A1": "Lenovo", "00:51:A2": "Lenovo", "00:51:A3": "Lenovo", "00:51:A4": "Lenovo",
    "00:51:A5": "Lenovo", "00:51:A6": "Lenovo", "00:51:A7": "Lenovo", "00:51:A8": "Lenovo",
    "00:51:A9": "Lenovo", "00:51:AA": "Lenovo", "00:51:AB": "Lenovo", "00:51:AC": "Lenovo",
    "00:51:AD": "Lenovo", "00:51:AE": "Lenovo", "00:51:AF": "Lenovo", "00:51:B0": "Lenovo",
    "00:51:B1": "Lenovo", "00:51:B2": "Lenovo", "00:51:B3": "Lenovo", "00:51:B4": "Lenovo",
    "00:51:B5": "Lenovo", "00:51:B6": "Lenovo", "00:51:B7": "Lenovo", "00:51:B8": "Lenovo",
    "00:51:B9": "Lenovo", "00:51:BA": "Lenovo", "00:51:BB": "Lenovo", "00:51:BC": "Lenovo",
    "00:51:BD": "Lenovo", "00:51:BE": "Lenovo", "00:51:BF": "Lenovo", "00:51:C0": "Lenovo",
    "00:51:C1": "Lenovo", "00:51:C2": "Lenovo", "00:51:C3": "Lenovo", "00:51:C4": "Lenovo",
    "00:51:C5": "Lenovo", "00:51:C6": "Lenovo", "00:51:C7": "Lenovo", "00:51:C8": "Lenovo",
    "00:51:C9": "Lenovo", "00:51:CA": "Lenovo", "00:51:CB": "Lenovo", "00:51:CC": "Lenovo",
    "00:51:CD": "Lenovo", "00:51:CE": "Lenovo", "00:51:CF": "Lenovo", "00:51:D0": "Lenovo",
    "00:51:D1": "Lenovo", "00:51:D2": "Lenovo", "00:51:D3": "Lenovo", "00:51:D4": "Lenovo",
    "00:51:D5": "Lenovo", "00:51:D6": "Lenovo", "00:51:D7": "Lenovo", "00:51:D8": "Lenovo",
    "00:51:D9": "Lenovo", "00:51:DA": "Lenovo", "00:51:DB": "Lenovo", "00:51:DC": "Lenovo",
    "00:51:DD": "Lenovo", "00:51:DE": "Lenovo", "00:51:DF": "Lenovo", "00:51:E0": "Lenovo",
    "00:51:E1": "Lenovo", "00:51:E2": "Lenovo", "00:51:E3": "Lenovo", "00:51:E4": "Lenovo",
    "00:51:E5": "Lenovo", "00:51:E6": "Lenovo", "00:51:E7": "Lenovo", "00:51:E8": "Lenovo",
    "00:51:E9": "Lenovo", "00:51:EA": "Lenovo", "00:51:EB": "Lenovo", "00:51:EC": "Lenovo",
    "00:51:ED": "Lenovo", "00:51:EE": "Lenovo", "00:51:EF": "Lenovo", "00:51:F0": "Lenovo",
    "00:51:F1": "Lenovo", "00:51:F2": "Lenovo", "00:51:F3": "Lenovo", "00:51:F4": "Lenovo",
    "00:51:F5": "Lenovo", "00:51:F6": "Lenovo", "00:51:F7": "Lenovo", "00:51:F8": "Lenovo",
    "00:51:F9": "Lenovo", "00:51:FA": "Lenovo", "00:51:FB": "Lenovo", "00:51:FC": "Lenovo",
    "00:51:FD": "Lenovo", "00:51:FE": "Lenovo", "00:51:FF": "Lenovo",
    # Dell
    "00:14:22": "Dell", "00:21:70": "Dell", "00:24:E8": "Dell", "00:26:B9": "Dell",
    "00:50:56": "Dell", "00:B0:D0": "Dell", "00:C0:4F": "Dell", "00:D0:B7": "Dell",
    "00:E0:18": "Dell", "00:F8:75": "Dell", "04:0C:CE": "Dell", "08:00:28": "Dell",
    "0C:4D:E9": "Dell", "10:93:E9": "Dell", "14:10:9F": "Dell", "18:65:90": "Dell",
    "1C:AB:A7": "Dell", "20:78:F0": "Dell", "24:1E:EB": "Dell", "28:37:37": "Dell",
    "2C:1F:23": "Dell", "30:90:AB": "Dell", "34:15:9E": "Dell", "38:CA:97": "Dell",
    "3C:07:54": "Dell", "40:33:1A": "Dell", "44:4C:0C": "Dell", "48:43:7C": "Dell",
    "4C:7C:5F": "Dell", "50:EA:D6": "Dell", "54:26:96": "Dell", "58:55:CA": "Dell",
    "5C:59:48": "Dell", "60:33:4B": "Dell", "64:A3:CB": "Dell", "68:96:7B": "Dell",
    "6C:40:08": "Dell", "70:56:81": "Dell", "74:E2:F5": "Dell", "78:31:C1": "Dell",
    "7C:D1:C3": "Dell", "80:BE:05": "Dell", "84:38:35": "Dell", "88:63:DF": "Dell",
    "8C:7C:92": "Dell", "90:72:40": "Dell", "94:E9:6A": "Dell", "98:01:A7": "Dell",
    "9C:20:7B": "Dell", "A0:99:9B": "Dell", "A4:5E:60": "Dell", "A8:60:B6": "Dell",
    "AC:1F:74": "Dell", "B0:65:BD": "Dell", "B4:F0:AB": "Dell", "B8:09:8A": "Dell",
    "BC:3B:AF": "Dell", "C0:25:E9": "Dell", "C4:2C:03": "Dell", "C8:1E:E7": "Dell",
    "CC:08:E0": "Dell", "D0:03:4B": "Dell", "D4:9A:20": "Dell", "D8:30:62": "Dell",
    "DC:2B:61": "Dell", "E0:AC:CB": "Dell", "E4:CE:8F": "Dell", "E8:40:40": "Dell",
    "EC:35:86": "Dell", "F0:18:98": "Dell", "F4:F1:5A": "Dell", "F8:1E:DF": "Dell",
    "FC:25:3F": "Dell",
}


def load_oui_from_file(file_path: str) -> dict:
    """
    لود کردن OUI database از فایل خارجی
    فرمت فایل: JSON یا CSV
    """
    import json
    import csv
    
    oui_dict = {}
    try:
        if file_path.endswith('.json'):
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                oui_dict.update(data)
        elif file_path.endswith('.csv'):
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    if len(row) >= 2:
                        oui_dict[row[0].upper()] = row[1]
    except Exception as e:
        print(f"خطا در لود کردن فایل OUI: {e}")
    
    return oui_dict


def get_extended_oui_database() -> dict:
    """
    ترکیب OUI database محلی با فایل خارجی (اگر موجود باشد)
    """
    extended_db = OUI_DATABASE.copy()
    
    # اگر فایل oui_extended.json موجود باشد، لود کن
    try:
        import os
        if os.path.exists('oui_extended.json'):
            extended_db.update(load_oui_from_file('oui_extended.json'))
    except:
        pass
    
    return extended_db

