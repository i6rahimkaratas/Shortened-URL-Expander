import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import requests
from urllib.parse import urlparse
import threading

class LinkExpander:
    def __init__(self, root):
        self.root = root
        self.root.title("Link Uzatıcı - Kısaltılmış Link Çözücü")
        self.root.geometry("600x500")
        self.root.configure(bg='#f0f0f0')
        
        # Ana frame
        main_frame = tk.Frame(root, bg='#f0f0f0', padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Başlık
        title_label = tk.Label(main_frame, text="Kısaltılmış Link Çözücü", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0', fg='#333')
        title_label.pack(pady=(0, 20))
        
        # Link girişi için frame
        input_frame = tk.Frame(main_frame, bg='#f0f0f0')
        input_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(input_frame, text="Kısaltılmış Link:", 
                font=('Arial', 10, 'bold'), bg='#f0f0f0').pack(anchor='w')
        
        self.url_entry = tk.Entry(input_frame, font=('Arial', 11), width=60)
        self.url_entry.pack(fill='x', pady=(5, 10))
        self.url_entry.bind('<Return>', lambda e: self.expand_url())
        
        # Buton frame
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(fill='x', pady=(0, 20))
        
        self.expand_btn = tk.Button(button_frame, text="Link'i Uzat", 
                                   command=self.expand_url, bg='#4CAF50', fg='white',
                                   font=('Arial', 10, 'bold'), padx=20, pady=5)
        self.expand_btn.pack(side='left', padx=(0, 10))
        
        self.clear_btn = tk.Button(button_frame, text="Temizle", 
                                  command=self.clear_all, bg='#f44336', fg='white',
                                  font=('Arial', 10, 'bold'), padx=20, pady=5)
        self.clear_btn.pack(side='left')
        
        # Sonuç alanı
        result_frame = tk.Frame(main_frame, bg='#f0f0f0')
        result_frame.pack(fill='both', expand=True)
        
        tk.Label(result_frame, text="Sonuç:", 
                font=('Arial', 10, 'bold'), bg='#f0f0f0').pack(anchor='w')
        
        self.result_text = scrolledtext.ScrolledText(result_frame, 
                                                    font=('Arial', 10), 
                                                    height=15,
                                                    wrap=tk.WORD)
        self.result_text.pack(fill='both', expand=True, pady=(5, 0))
        
        # Durum çubuğu
        self.status_var = tk.StringVar()
        self.status_var.set("Hazır")
        status_bar = tk.Label(root, textvariable=self.status_var, 
                             relief=tk.SUNKEN, anchor='w', bg='#ddd')
        status_bar.pack(side='bottom', fill='x')
        
        # Yaygın kısaltma servisleri
        self.short_services = [
            'bit.ly', 'tinyurl.com', 'goo.gl', 't.co', 'short.link',
            'ow.ly', 'buff.ly', 'is.gd', 'v.gd', 'tiny.cc'
        ]

    def expand_url(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Uyarı", "Lütfen bir URL girin!")
            return
        
        # URL'nin başında http/https yoksa ekle
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        # Threading kullanarak UI'yi dondurmamak için
        self.expand_btn.config(state='disabled', text='İşleniyor...')
        self.status_var.set("Link uzatılıyor...")
        
        thread = threading.Thread(target=self._expand_url_thread, args=(url,))
        thread.daemon = True
        thread.start()

    def _expand_url_thread(self, url):
        try:
            # Maksimum yönlendirme sayısı
            max_redirects = 10
            current_url = url
            redirect_chain = [current_url]
            
            for i in range(max_redirects):
                try:
                    # HEAD request kullanarak sadece header'ları al
                    response = requests.head(current_url, 
                                           allow_redirects=False, 
                                           timeout=10,
                                           headers={
                                               'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                                           })
                    
                    # Yönlendirme var mı kontrol et
                    if response.status_code in [301, 302, 303, 307, 308]:
                        new_url = response.headers.get('Location')
                        if new_url:
                            # Relative URL'leri absolute'a çevir
                            if new_url.startswith('/'):
                                parsed_url = urlparse(current_url)
                                new_url = f"{parsed_url.scheme}://{parsed_url.netloc}{new_url}"
                            elif not new_url.startswith(('http://', 'https://')):
                                new_url = f"https://{new_url}"
                            
                            current_url = new_url
                            redirect_chain.append(current_url)
                        else:
                            break
                    else:
                        # Yönlendirme yok, son URL'ye ulaştık
                        break
                        
                except requests.exceptions.RequestException:
                    # HEAD request başarısız olursa GET dene
                    try:
                        response = requests.get(current_url, 
                                              allow_redirects=False, 
                                              timeout=10,
                                              headers={
                                                  'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                                              })
                        
                        if response.status_code in [301, 302, 303, 307, 308]:
                            new_url = response.headers.get('Location')
                            if new_url:
                                if new_url.startswith('/'):
                                    parsed_url = urlparse(current_url)
                                    new_url = f"{parsed_url.scheme}://{parsed_url.netloc}{new_url}"
                                elif not new_url.startswith(('http://', 'https://')):
                                    new_url = f"https://{new_url}"
                                
                                current_url = new_url
                                redirect_chain.append(current_url)
                            else:
                                break
                        else:
                            break
                    except:
                        break
            
            # Sonuçları UI'ye yaz
            self.root.after(0, self._display_results, url, redirect_chain, current_url)
            
        except Exception as e:
            self.root.after(0, self._display_error, str(e))

    def _display_results(self, original_url, redirect_chain, final_url):
        self.result_text.delete(1.0, tk.END)
        
        result = f"Orijinal URL: {original_url}\n"
        result += "=" * 60 + "\n\n"
        
        if len(redirect_chain) > 1:
            result += "Yönlendirme Zinciri:\n"
            for i, url in enumerate(redirect_chain, 1):
                result += f"{i}. {url}\n"
            
            result += "\n" + "=" * 60 + "\n"
            result += f"SON URL: {final_url}\n"
            result += "=" * 60 + "\n\n"
            
            # URL analizi
            parsed_original = urlparse(original_url)
            parsed_final = urlparse(final_url)
            
            result += "ANALIZ:\n"
            result += f"• Toplam yönlendirme sayısı: {len(redirect_chain) - 1}\n"
            result += f"• Orijinal domain: {parsed_original.netloc}\n"
            result += f"• Hedef domain: {parsed_final.netloc}\n"
            
            # Kısaltma servisi kontrolü
            if any(service in parsed_original.netloc for service in self.short_services):
                result += "• Bu yaygın bir URL kısaltma servisi\n"
                
        else:
            result += "Bu URL zaten kısaltılmamış veya yönlendirme yok.\n"
            result += f"Mevcut URL: {final_url}"
        
        self.result_text.insert(tk.END, result)
        
        # UI'yi normale döndür
        self.expand_btn.config(state='normal', text='Link\'i Uzat')
        self.status_var.set(f"Tamamlandı - {len(redirect_chain)} adım")

    def _display_error(self, error_msg):
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, f"HATA: {error_msg}\n\n")
        self.result_text.insert(tk.END, "Olası nedenler:\n")
        self.result_text.insert(tk.END, "• Geçersiz URL formatı\n")
        self.result_text.insert(tk.END, "• İnternet bağlantı problemi\n")
        self.result_text.insert(tk.END, "• Hedef site erişilemez durumda\n")
        self.result_text.insert(tk.END, "• Güvenlik duvarı engellemesi\n")
        
        self.expand_btn.config(state='normal', text='Link\'i Uzat')
        self.status_var.set("Hata oluştu")

    def clear_all(self):
        self.url_entry.delete(0, tk.END)
        self.result_text.delete(1.0, tk.END)
        self.status_var.set("Hazır")

def main():
    root = tk.Tk()
    app = LinkExpander(root)
    root.mainloop()

if __name__ == "__main__":
    main()