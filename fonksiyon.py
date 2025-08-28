import tkinter as tk
from tkinter import messagebox, simpledialog
import sounddevice as sd
from scipy.io.wavfile import write, read
import os
import threading
import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import queue
import shutil
import pyperclip
import platform
import subprocess

is_recording = False
is_playing = False
is_paused = False
ses_verisi = None
input_device_index = None
fs = 44100
channels = 2
recordings_dir = "recordings"
PLOT_BUFFER_SIZE = 1024
audio_queue = queue.Queue()
categories = ["Tüm Kategoriler", "İş", "Okul", "Toplantı", "Kişisel Notlar", "Diğer"]

player_thread = None
play_status_event = threading.Event()


recording_thread = None #kayıt tutucu

# Kayıt klasörünü oluşturur
if not os.path.exists(recordings_dir):
    os.makedirs(recordings_dir)

def wav_süresi(filepath):
    try:
        rate, data = read(filepath)
        return len(data) / rate #Toplam örnek sayısı, saniyedeki örnek sayısına bölünerek dosyanın toplam süresi saniye cinsinden bulunur. 
    except Exception as e:
        print(f"Süre hesaplama hatası: {e}")
        return 0

def find_input_device():
    try:
        varsayılan = sd.default.device[0]
        return varsayılan
    except Exception as e:
        messagebox.showerror("Hata", f"Varsayılan mikrofon bulunamadı: {e}")
        return None

def update_file_list(file_listbox, current_category, search_entry):
    file_listbox.delete(0, tk.END)
    selected_category = current_category.get()
    search_query = search_entry.get()
    
    for filename in os.listdir(recordings_dir):
        if filename.endswith(".wav") and search_query.lower() in filename.lower():
            file_category = "Diğer"
            for cat in categories:
                if cat != "Tüm Kategoriler" and cat != "Diğer" and filename.startswith(f"{cat}_"):
                    file_category = cat
                    break
            if selected_category == "Tüm Kategoriler" or file_category == selected_category:
                filepath = os.path.join(recordings_dir, filename)
                duration = wav_süresi(filepath)
                file_listbox.insert(tk.END, f"[{file_category}] {filename} ({duration:.2f} sn)")

def ses_dalgasi(root, fig, ax, line):
    #fig grafik penceresi, ax grafik eksenleri ve line dalga formu
    global audio_queue, is_recording
    #is_recording kayıtın devam edip etmediğini kontrol eder.
    try:
        if not audio_queue.empty():
            data = audio_queue.get()
            y_data = np.mean(data, axis=1) #Ses verisi tek kanallı hale getirilir.
            line.set_ydata(y_data)
            fig.canvas.draw_idle()
    except Exception as e:
        print(f"Görselleştirme hatası: {e}")
    if is_recording:
        #kayıt işlemi devam ederse grafiği güncelleme 30 milisaniye olarak ayarlanır.
        root.after(50, lambda: ses_dalgasi(root, fig, ax, line))

def record_audio_stream():
    global ses_verisi, is_recording
    stream_data = []
    try:
        with sd.InputStream(samplerate=fs, channels=channels) as stream:
            while is_recording:
                data, overflowed = stream.read(PLOT_BUFFER_SIZE)
                audio_queue.put(data)
                stream_data.append(data)
            ses_verisi= np.concatenate(stream_data, axis=0)
    except Exception as e:
        messagebox.showerror("Hata", f"Mikrofon erişim hatası: {e}")
        # Hata durumunda kayıt durdurulur ve ana iş parçacığına bilgi verilir
        is_recording = False

def start_recording(status_label, ax, fig):
    global is_recording, ses_verisi , recording_thread
    if is_recording:
        messagebox.showinfo("Bilgi", "Zaten kayıt yapılıyor!")
        return

    ses_verisi= None
    is_recording = True
    status_label.config(text="Kayıt devam ediyor...")
    
    ax.clear()
    ax.set_ylim([-1, 1])
    ax.set_xlim([0, PLOT_BUFFER_SIZE])
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_facecolor("#2b2b2b")
    fig.patch.set_facecolor("#f0f0f0")
    
    line, = ax.plot(np.zeros(PLOT_BUFFER_SIZE), color='skyblue')
    fig.canvas.draw()
    
    # İş parçacığını başlat ve global değişkene at
    recording_thread = threading.Thread(target=record_audio_stream)
    recording_thread.start()
    
    ses_dalgasi(status_label.master, fig, ax, line)

def stop_recording(status_label, file_listbox, current_category, search_entry):
    global is_recording, ses_verisi , recording_thread
    if not is_recording:
        messagebox.showinfo("Bilgi", "Kayıt yapılmıyor!")
        return

    # is_recording bayrağını False yapıyoruz
    is_recording = False
    sd.stop()
    status_label.config(text="Kayıt durduruluyor, lütfen bekleyin...")
    
    # Kayıt iş parçacığının bitmesini bekliyoruz
    if recording_thread and recording_thread.is_alive():
        recording_thread.join()

    status_label.config(text="Kayıt durduruldu.")
    
    if ses_verisi is None or len(ses_verisi)== 0:
        messagebox.showinfo("Bilgi", "Kaydedilecek ses verisi yok.")
        return
        
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_filename = os.path.join(recordings_dir, f"Diğer_{timestamp}.wav")
    
    try:
        write(output_filename, fs, ses_verisi)
        status_label.config(text=f"Ses dosyası '{output_filename}' olarak kaydedildi.")
        messagebox.showinfo("Başarılı", f"Ses dosyası '{output_filename}' olarak kaydedildi.")
        update_file_list(file_listbox, current_category, search_entry)
    except Exception as e:
        messagebox.showerror("Hata", f"Dosya kaydetme hatası: {e}")

def change_category(file_listbox, current_category):
    try:
        selected_index = file_listbox.curselection()
        if not selected_index:
            messagebox.showinfo("Bilgi", "Kategorisini değiştirmek için bir dosya seçin!")
            return
        selected_item = file_listbox.get(selected_index[0])
        old_filename = selected_item.split("] ")[1].split(" (")[0]
        old_file_path = os.path.join(recordings_dir, old_filename)
        if not os.path.exists(old_file_path):
            messagebox.showerror("Hata", "Dosya bulunamadı.")
            return
        new_category = simpledialog.askstring("Kategori Değiştir", "Yeni kategori adını girin:", initialvalue=current_category.get())
        if new_category:
            if new_category not in categories:
                categories.append(new_category)
            clean_filename = old_filename.split("_", 1)[-1]
            new_filename = f"{new_category}_{clean_filename}"
            new_file_path = os.path.join(recordings_dir, new_filename)
            os.rename(old_file_path, new_file_path)
            messagebox.showinfo("Başarılı", f"Dosya kategorisi '{new_category}' olarak değiştirildi.")
            update_file_list(file_listbox, current_category, tk.StringVar())
    except Exception as e:
        messagebox.showerror("Hata", f"Kategori değiştirme hatası: {e}")

def play_audio_thread(file_path, status_label):
    global is_playing, is_paused
    try:
        rate, data = read(file_path)
        with sd.OutputStream(samplerate=rate, channels=data.shape[1] if data.ndim > 1 else 1) as stream:
            is_playing = True
            current_position = 0
            while is_playing and current_position < len(data):
                play_status_event.wait()
                if not is_playing:
                    break
                chunk_size = 1024
                end_position = min(current_position + chunk_size, len(data))
                chunk = data[current_position:end_position]
                stream.write(chunk)
                current_position = end_position
            is_playing = False
            status_label.config(text="Oynatma bitti.")
    except Exception as e:
        messagebox.showerror("Hata", f"Oynatma hatası: {e}")
        is_playing = False

def start_playback(file_listbox, status_label):
    global is_playing, is_paused, player_thread
    if is_playing and not is_paused:
        messagebox.showinfo("Bilgi", "Zaten bir kayıt oynatılıyor.")
        return
    if is_paused:
        is_paused = False
        play_status_event.set()
        status_label.config(text="Oynatma devam ediyor...")
    else:
        try:
            selected_index = file_listbox.curselection()
            if not selected_index:
                messagebox.showinfo("Bilgi", "Oynatmak için bir dosya seçin!")
                return
            selected_item = file_listbox.get(selected_index[0])
            selected_filename = selected_item.split("] ")[1].split(" (")[0]
            file_path = os.path.join(recordings_dir, selected_filename)
            if os.path.exists(file_path):
                status_label.config(text=f"'{selected_filename}' oynatılıyor...")
                play_status_event.set()
                player_thread = threading.Thread(target=play_audio_thread, args=(file_path, status_label,))
                player_thread.start()
            else:
                messagebox.showerror("Hata", "Dosya bulunamadı.")
                update_file_list(file_listbox, tk.StringVar(), tk.StringVar())
        except Exception as e:
            messagebox.showerror("Hata", f"Oynatma hatası: {e}")

def pause_playback(status_label):
    global is_paused, is_playing, play_status_event
    if is_playing and not is_paused:
        is_paused = True
        play_status_event.clear()
        status_label.config(text="Oynatma duraklatıldı.")
    else:
        messagebox.showinfo("Bilgi", "Şu anda oynatılan bir kayıt yok.")

def stop_playback(status_label):
    global is_playing, is_paused, play_status_event, player_thread
    if is_playing or is_paused:
        is_playing = False
        is_paused = False
        play_status_event.set()
        if player_thread and player_thread.is_alive():
            player_thread.join(timeout=1)
            if player_thread.is_alive():
                sd.stop()
                status_label.config(text="Oynatma durduruldu (zorla).")
            else:
                status_label.config(text="Oynatma durduruldu.")
        else:
            status_label.config(text="Oynatma durduruldu.")
    else:
        messagebox.showinfo("Bilgi", "Şu anda oynatılan bir kayıt yok.")

def delete_selected_audio(file_listbox):
    try:
        selected_index = file_listbox.curselection()
        if not selected_index:
            messagebox.showinfo("Bilgi", "Silmek için bir dosya seçin!")
            return
        selected_item = file_listbox.get(selected_index[0])
        selected_filename = selected_item.split("] ")[1].split(" (")[0]
        file_path = os.path.join(recordings_dir, selected_filename)
        if messagebox.askyesno("Silme Onayı", f"'{selected_filename}' dosyasını silmek istediğinizden emin misiniz?"):
            os.remove(file_path)
            messagebox.showinfo("Başarılı", f"'{selected_filename}' başarıyla silindi.")
            update_file_list(file_listbox, tk.StringVar(), tk.StringVar())
            file_listbox.master.winfo_children()[0].config(text=f"'{selected_filename}' silindi.")
    except Exception as e:
        messagebox.showerror("Hata", f"Dosya silme hatası: {e}")

def share_selected_audio(file_listbox):
    try:
        selected_index = file_listbox.curselection()
        if not selected_index:
            messagebox.showinfo("Bilgi", "Paylaşmak için bir dosya seçin!")
            return
        selected_item = file_listbox.get(selected_index[0])
        selected_filename = selected_item.split("] ")[1].split(" (")[0]
        file_path = os.path.join(recordings_dir, selected_filename)
        if os.path.exists(file_path):
            if platform.system() == 'Windows':
                os.startfile(os.path.normpath(file_path))
            elif platform.system() == 'Darwin':
                os.system(f'open -R "{file_path}"')
            else:
                os.system(f'xdg-open "{os.path.dirname(file_path)}"')
            messagebox.showinfo("Başarılı", f"Dosya '{selected_filename}' konumunda açıldı.\nBuradan manuel olarak paylaşabilirsiniz.")
        else:
            messagebox.showerror("Hata", "Paylaşılacak dosya bulunamadı.")
            update_file_list(file_listbox, tk.StringVar(), tk.StringVar())
    except Exception as e:
        messagebox.showerror("Hata", f"Paylaşma hatası: {e}")

def copy_path_to_clipboard(file_listbox):
    try:
        selected_index = file_listbox.curselection()
        if not selected_index:
            messagebox.showinfo("Bilgi", "Kopyalamak için bir dosya seçin!")
            return
        selected_item = file_listbox.get(selected_index[0])
        selected_filename = selected_item.split("] ")[1].split(" (")[0]
        file_path = os.path.join(recordings_dir, selected_filename)
        if os.path.exists(file_path):
            pyperclip.copy(os.path.abspath(file_path))
            messagebox.showinfo("Başarılı", "Dosya yolu panoya kopyalandı!")
        else:
            messagebox.showerror("Hata", "Kopyalanacak dosya bulunamadı.")
            update_file_list(file_listbox, tk.StringVar(), tk.StringVar())
    except Exception as e:
        messagebox.showerror("Hata", f"Kopyalama hatası: {e}")