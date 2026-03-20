import imaplib
import email
from email.header import decode_header
import getpass
import datetime

def connect_to_email(host, user, password):
    print(f"Menghubungkan ke {host}...")
    mail = imaplib.IMAP4_SSL(host)
    mail.login(user, password)
    return mail

def list_folders(mail):
    print("\nDaftar Folder Anda:")
    status, folders = mail.list()
    for folder in folders:
        print(folder.decode())

def search_and_move(mail, search_query, target_folder):
    mail.select("INBOX")
    status, messages = mail.search(None, search_query)
    
    email_ids = messages[0].split()
    print(f"Ditemukan {len(email_ids)} email yang cocok.")
    
    if not email_ids:
        return

    # Buat folder jika belum ada (hanya jika didukung)
    mail.create(target_folder)
    
    for e_id in email_ids:
        # Pindahkan email
        mail.copy(e_id, target_folder)
        mail.store(e_id, '+FLAGS', '\\Deleted')
    
    mail.expunge()
    print(f"Berhasil memindahkan {len(email_ids)} email ke '{target_folder}'.")

def main():
    print("=== Perapi Email Sederhana ===")
    host = input("Masukkan server IMAP (misal: imap.gmail.com): ")
    user = input("Masukkan email: ")
    password = getpass.getpass("Masukkan password (atau App Password): ")
    
    try:
        mail = connect_to_email(host, user, password)
        
        while True:
            print("\nMenu:")
            print("1. Lihat daftar folder")
            print("2. Pindahkan email lama ke Archive (Contoh: Older than 30 days)")
            print("3. Cari dan pindahkan email berdasarkan pengirim")
            print("4. Hapus email yang sudah lama (Contoh: Older than 1 year)")
            print("5. Keluar")
            
            pilihan = input("Pilih menu (1-5): ")
            
            if pilihan == '1':
                list_folders(mail)
            elif pilihan == '2':
                days = int(input("Berapa hari usia minimal email yang ingin dipindahkan? "))
                date = (datetime.date.today() - datetime.timedelta(days=days)).strftime("%d-%b-%Y")
                search_query = f'(SENTBEFORE {date})'
                target = "Archive_Old"
                search_and_move(mail, search_query, target)
            elif pilihan == '3':
                sender = input("Masukkan email pengirim (atau kata kunci): ")
                search_query = f'(FROM "{sender}")'
                target = input("Pindahkan ke folder mana? ")
                search_and_move(mail, search_query, target)
            elif pilihan == '4':
                days = int(input("Berapa hari usia minimal email yang ingin dihapus? "))
                date = (datetime.date.today() - datetime.timedelta(days=days)).strftime("%d-%b-%Y")
                search_query = f'(SENTBEFORE {date})'
                mail.select("INBOX")
                status, messages = mail.search(None, search_query)
                email_ids = messages[0].split()
                print(f"Ditemukan {len(email_ids)} email yang cocok untuk dihapus.")
                
                if email_ids:
                    for e_id in email_ids:
                        mail.store(e_id, '+FLAGS', '\\Deleted')
                    mail.expunge()
                    print(f"Berhasil menghapus {len(email_ids)} email.")
                else:
                    print("Tidak ada email yang cocok untuk dihapus.")          
            else:
                print("Pilihan tidak valid.")
        
        mail.logout()
        print("Selesai.")
        
    except Exception as e:
        print(f"Terjadi kesalahan: {e}")

if __name__ == "__main__":
    main()
