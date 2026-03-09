from selenium import webdriver
import time
import os
import pandas as pd
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import re


EMOJI_CLEANER = re.compile(
    "["
    "\U0001F600-\U0001F64F"  # emoticons
    "\U0001F300-\U0001F5FF"  # symbols
    "\U0001F680-\U0001F6FF"  # transport
    "\U0001F1E0-\U0001F1FF"  # flags
    "\U00002500-\U00002BEF"  # misc
    "\U00002702-\U000027B0"
    "\U00002702-\U000027B0"
    "\U000024C2-\U0001F251"
    "\U0001f926-\U0001f937"
    "\U00010000-\U0010ffff"
    "\u2640-\u2642" 
    "\u2600-\u2B55"
    "\u200d"
    "\u23cf"
    "\u23e9"
    "\u231a"
    "\ufe0f" 
    "\u3030"
    "]+",
    flags=re.UNICODE
)



class MercadoLivreScrapper:

    def __init__ (self):
        self.driver = webdriver.Firefox()
        self.wait = WebDriverWait(self.driver, 20)


    def scrapper (self, MLlink: str, rev_amount: int = 20)-> list:
        try:
            self.driver.get(MLlink)
            print(f"Opened the driver: {self.driver.title}")
            
            # Aceitar cookies
            try:
                cookie = self.wait.until(
                    EC.element_to_be_clickable(
                        (By.XPATH, "//button[contains(text(), 'Aceitar cookies')]")
                    )
                )
                cookie.click()
                time.sleep(0.5)
            except:
                pass

            botao = self.wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(text(), 'Mostrar todas as opiniões')]")
                )
            )
            botao.click()
            time.sleep(0.5)
            
            iframe = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "iframe[id*='reviews']"))
            )
            self.driver.switch_to.frame(iframe)
            time.sleep(0.5)
            
            # 🔽 Esperar reviews carregarem e coletar 30 reviews
            reviews = []
            tentativas = 0
            max_tentativas = 3
            
            while len(reviews) < rev_amount and tentativas < max_tentativas:
                # Procurar por elementos de review com seletores mais específicos
                reviews_elements = self.driver.find_elements(
                    By.XPATH, 
                    "//p[contains(@class, 'review') or contains(@class, 'comment') or contains(@class, 'opinion')]"
                )
                
                # Se não encontrar com classes, tentar pegar todos os parágrafos
                if not reviews_elements:
                    reviews_elements = self.driver.find_elements(By.TAG_NAME, "p")
                
                # Extrair textos únicos
                textos_vistos = set()
                for elem in reviews_elements:
                    try:
                        texto = elem.text.strip().lower()
                        if len(texto) > 20 and texto not in textos_vistos:
                            textos_vistos.add(texto.lower())
                            if texto not in reviews:
                                texto_wo_em = EMOJI_CLEANER.sub('', texto)
                                texto_comm = texto_wo_em.replace(",", " ")
                                reviews.append(texto)
                    except:
                        continue
                
                # Se já temos 30 ou mais, parar
                if len(reviews) >= rev_amount:
                    break
                
                # Tentar rolar a página para carregar mais reviews
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(0.5)
                tentativas += 1

            raw_text = reviews[:rev_amount]
            
            true_rev = pd.Series([s.replace(",", " ") for s in raw_text])


            return true_rev


        finally:
            self.driver.quit()
 
    def filemanage (self, df, file_name: str = "raw_reviews", arq: str = "csv", path = None):

        if path is None:
            path = f"{os.getcwd()}/data/raw/"

        print (f'saved at: {path}')
        os.makedirs(path, exist_ok=True)

        df.to_csv(f"{path}{file_name}.csv")


#if __name__ == "__main__":
