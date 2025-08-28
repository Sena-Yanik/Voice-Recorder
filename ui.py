import tkinter as tk
from tkinter import messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import fonksiyon
from PIL import Image, ImageTk

class VoiceRecorderUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Ses Kaydedici")
        #self.root.geometry("850x800")

        # Pencere simgesini PNG dosyasından ayarla
        try:
            ikon_resmi = Image.open(r"C:\Users\LENOVO\Desktop\Voice Recorder\ikon.png")
            self.ikon = ImageTk.PhotoImage(ikon_resmi)
            self.root.iconphoto(True, self.ikon)
        except Exception as e:
            print(f"İkon yüklenirken hata oluştu: {e}")

        # Arka plan görselini ayarla
        self.setup_background()
        
        self.current_category = tk.StringVar(value=fonksiyon.categories[0])

        # Arayüz bileşenlerini oluştur
        self.create_widgets()

    def setup_background(self):
        # Arka plan görselini yükle
        self.original_image = Image.open("background.jpg")
        
        # Etiketi oluştur ve yerleştir (tüm widget'ların arkasında kalması için)
        self.background_label = tk.Label(self.root)
        self.background_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Pencere boyutu değiştiğinde görseli yeniden boyutlandırmak için olayı bağla
        self.root.bind('<Configure>', self.resize_background)
        
        # İlk yüklemede görseli pencere boyutuna göre ayarla
        self.resize_background(None)

    def resize_background(self, event):
        # Pencerenin mevcut boyutlarını al
        new_width = self.root.winfo_width()
        new_height = self.root.winfo_height()

        # Eğer pencere henüz oluşmamışsa (ilk çağrım), boyutlar 1 olabilir, bu durumda varsayılan değeri kullan
        if new_width < 1:
            new_width = 800
        if new_height < 1:
            new_height = 850

        # Orijinal görseli yeni boyutlara göre yeniden boyutlandır
        resized_image = self.original_image.resize((new_width, new_height), Image.LANCZOS)
        
        # Tkinter için PhotoImage objesine dönüştür
        self.background_photo = ImageTk.PhotoImage(resized_image)
        
        # Etiketi güncelleyerek yeni görseli göster
        self.background_label.config(image=self.background_photo)
        self.background_label.image = self.background_photo # Referansı koru

    def create_widgets(self):
        # Durum etiketi
        self.status_label = tk.Label(self.root, text="Hazır", font=("Helvetica", 12))
        self.status_label.pack(pady=10)

        # Butonlar (Kayıt Kontrolü)
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=5)
        
        self.start_button = tk.Button(button_frame, text="Kayıt Başlat ▶️", command=self.start_recording_wrapper, font=("Helvetica", 12))
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = tk.Button(button_frame, text="Kayıt Durdur ⏸️", command=self.stop_recording_wrapper, font=("Helvetica", 12))
        self.stop_button.pack(side=tk.LEFT, padx=5)

        # Dalga formu görselleştirme alanı
        self.fig, self.ax = fonksiyon.plt.subplots(figsize=(6, 2), dpi=100)
        self.ax.set_ylim([-1, 1])
        self.ax.set_xlim([0, fonksiyon.PLOT_BUFFER_SIZE])
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.ax.set_facecolor("#2b2b2b")
        self.fig.patch.set_facecolor("#2b2b2b")##f0f0f0
        self.line, = self.ax.plot(fonksiyon.np.zeros(fonksiyon.PLOT_BUFFER_SIZE), color='skyblue')

        self.plot_canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.plot_canvas_widget = self.plot_canvas.get_tk_widget()
        self.plot_canvas_widget.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        # Kategori ve Arama Çubuğu
        search_frame = tk.Frame(self.root)
        search_frame.pack(pady=5, padx=10, fill=tk.X)
        
        category_label = tk.Label(search_frame, text="Kategori Seç:", font=("Helvetica", 10))
        category_label.pack(side=tk.LEFT, padx=(0, 5))
        self.category_menu = tk.OptionMenu(search_frame, self.current_category, *fonksiyon.categories, command=self.search_files)
        self.category_menu.config(font=("Helvetica", 10))
        self.category_menu.pack(side=tk.LEFT, padx=(0, 10))
        
        search_label = tk.Label(search_frame, text="Kayıt Ara:", font=("Helvetica", 10))
        search_label.pack(side=tk.LEFT, padx=(0, 5))
        self.search_entry = tk.Entry(search_frame, font=("Helvetica", 10))
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.search_entry.bind("<KeyRelease>", self.search_files)

        # Kayıt listesi
        list_label = tk.Label(self.root, text="Kayıtlı Sesler", font=("Helvetica", 12, "bold"))
        list_label.pack(pady=10)
        
        self.file_listbox = tk.Listbox(self.root, font=("Helvetica", 10), width=60, height=10)
        self.file_listbox.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)

        # Liste butonları
        list_button_frame = tk.Frame(self.root)
        list_button_frame.pack(pady=5)
        list_button_frame['bg'] = "#36064f"
        
        play_button = tk.Button(list_button_frame, text="Oynat / Devam Et ▶️", command=self.start_playback_wrapper, font=("Helvetica", 12))
        play_button.pack(side=tk.LEFT, padx=5)
        
        pause_button = tk.Button(list_button_frame, text="Duraklat ⏸️", command=self.pause_playback_wrapper, font=("Helvetica", 12))
        pause_button.pack(side=tk.LEFT, padx=5)
        
        stop_play_button = tk.Button(list_button_frame, text="Durdur ⏹️", command=self.stop_playback_wrapper, font=("Helvetica", 12))
        stop_play_button.pack(side=tk.LEFT, padx=5)
        
        delete_button = tk.Button(list_button_frame, text="Sil 🗑️", command=self.delete_selected_audio_wrapper, font=("Helvetica", 12))
        delete_button.pack(side=tk.LEFT, padx=5)
        
        change_category_button = tk.Button(list_button_frame, text="Kategoriyi Değiştir 🔄️", command=self.change_category_wrapper, font=("Helvetica", 12))
        change_category_button.pack(side=tk.LEFT, padx=5)
        
        share_button = tk.Button(list_button_frame, text="Paylaş", command=self.share_selected_audio_wrapper, font=("Helvetica", 12))
        share_button.pack(side=tk.LEFT, padx=5)
        
        copy_path_button = tk.Button(list_button_frame, text="Yolu Kopyala", command=self.copy_path_to_clipboard_wrapper, font=("Helvetica", 12))
        copy_path_button.pack(side=tk.LEFT, padx=5)

    # UI olayları için sarmalayıcı (wrapper) fonksiyonlar
    def start_recording_wrapper(self):
        fonksiyon.start_recording(self.status_label, self.ax, self.fig)

    def stop_recording_wrapper(self):
        fonksiyon.stop_recording(self.status_label, self.file_listbox, self.current_category, self.search_entry)

    def search_files(self, event=None):
        fonksiyon.update_file_list(self.file_listbox, self.current_category, self.search_entry)

    def start_playback_wrapper(self):
        fonksiyon.start_playback(self.file_listbox, self.status_label)

    def pause_playback_wrapper(self):
        fonksiyon.pause_playback(self.status_label)
        
    def stop_playback_wrapper(self):
        fonksiyon.stop_playback(self.status_label)

    def delete_selected_audio_wrapper(self):
        fonksiyon.delete_selected_audio(self.file_listbox)
        self.status_label.config(text=f"Dosya silindi.")
        
    def change_category_wrapper(self):
        fonksiyon.change_category(self.file_listbox, self.current_category)

    def share_selected_audio_wrapper(self):
        fonksiyon.share_selected_audio(self.file_listbox)

    def copy_path_to_clipboard_wrapper(self):
        fonksiyon.copy_path_to_clipboard(self.file_listbox)