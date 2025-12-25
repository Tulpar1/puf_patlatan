from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import random
from pathlib import Path

def get_random_content(pics_dir="pictures", texts_dir="texts"):
    pics_path = Path(pics_dir).resolve()
    texts_path = Path(texts_dir).resolve()

    valid_extensions = ('.png', '.jpg', '.jpeg', '.JPG', '.PNG')
    
    # 1. Klasördeki görselleri listele
    all_pics = [f for f in pics_path.iterdir() if f.suffix in valid_extensions]
    
    # 2. Hem görseli hem txt'si olan "eşleşen" isimleri bul
    matches = []
    for pic in all_pics:
        txt_file = texts_path / f"{pic.stem}.txt"
        
        if txt_file.exists():
            matches.append({
                "pic_path": str(pic),
                "txt_path": str(txt_file),
                "name": pic.stem
            })

    if not matches:
        raise FileNotFoundError("Eşleşen (görsel + txt) çifti bulunamadı!")

    # 3. Rastgele bir çift seç
    selected = random.choice(matches)
    
    with open(selected["txt_path"], "r", encoding="utf-8") as f:
        raw_content = f.read().strip()
        
        if "|" in raw_content:
            p_name, p_desc = map(str.strip, raw_content.split('|', 1))
        else:
            # Eğer dosyada '|' unutulmuşsa hata vermemesi için fallback
            p_name = Path(selected["pic"]).stem
            p_desc = raw_content

    return selected["pic_path"], p_desc, p_name


def puf_patlatan(url, email, password):
    
    chrome_options = Options()
    chrome_options.add_experimental_option("detach", True)
    # chrome_options.add_argument("--headless")  # Tarayıcıyı görünmez modda çalıştırmak istersen
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:

        driver.get(url)
        wait = WebDriverWait(driver, 10) 
   
        email_field = wait.until(EC.presence_of_element_located((By.ID, "login-email")))
        email_field.clear()
        email_field.send_keys(email)
        
        password_field = driver.find_element(By.ID, "login-password")
        password_field.clear()
        password_field.send_keys(password)
        

        login_button = driver.find_element(By.XPATH, "//form//button[@type='submit']")
        login_button.click()
        
        wait.until(EC.url_contains("/home"))
        print("Login Başarılı!")
        
        wait = WebDriverWait(driver, 5)
        try:
            confirm = input("Patlatmayı başlatmak için 'Y' tuşuna basın, iptal için herhangi bir tuş:")
            print("Kapatmak için CRTL+C")
            if confirm.upper() != 'Y':
                print("İşlem iptal edildi.")
                return


            for _ in range(50):
                time.sleep(2)
                create_playlist_button = driver.find_element(By.XPATH, "/html/body/div[1]/div/nav/div/ul/li[4]/button")
                create_playlist_button.click()
                print("Create Playlist sayfasına yönlendiriliyor...")

                wait.until(EC.url_contains("/app/create-playlist"))
                print(f"Şu an {driver.current_url} sayfasındasın ")


                pic_file, playlist_desc, playlist_name = get_random_content("pictures", "texts")

                fill_title = driver.find_element(By.ID, "title")
                fill_title.clear()
                fill_title.send_keys(playlist_name)
                print(f"Playlist adı: {playlist_name}")
                fill_description = driver.find_element(By.ID, "description")
                fill_description.clear()
                fill_description.send_keys(playlist_desc)
                print(f"Playlist açıklaması: {playlist_desc}")            
                file_input = wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='file']")))

                file_input.send_keys(pic_file)

                uploaded_img = wait.until(EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "img[alt='Playlist cover']")
                ))
                img_src = uploaded_img.get_attribute("src")
                if "cloudinary" in img_src:
                    print(f"Başarılı! Görsel Cloudinary'ye yüklendi: {img_src}")       
                try:
                    driver.execute_script("arguments[0].style.display = 'block'; arguments[0].style.opacity = '1';", file_input)
                    file_input.send_keys(pic_file)
                    print("JavaScript müdahalesi ile yüklendi.")
                except:
                    print("JS müdahalesi de başarısız oldu.")

                wait_long = WebDriverWait(driver, 15) 
                song_rows = wait_long.until(EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "div.flex.items-center.gap-4.p-3.cursor-pointer")
                ))
                for row in song_rows:
                    driver.execute_script("arguments[0].click();", row)
                try:
                    save_button = driver.find_element(By.XPATH, "//form//button[@type='submit']")
                    save_button.click()
                except Exception as e:
                    pass       

                continue

        except KeyboardInterrupt:
            print("\n[DURDURULDU] Kullanıcı tarafından işlem kesildi.")
    except Exception as e:
        print(f"Hata oluştu: {e}")
        
if __name__ == "__main__":
    TARGET_URL = "https://soundpuff.netlify.app/auth" 
    EMAIL = "a@a.com"
    PASS = "123456789"

    puf_patlatan(TARGET_URL, EMAIL, PASS)