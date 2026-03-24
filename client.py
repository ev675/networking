import socket
import threading


Host = "127.0.0.1"   
port = 1234

clint_skt= socket.socket(socket.AF_INET,socket.SOCK_STREAM)
clint_skt.connect((Host,port))

username= input("Enter your name :->")
clint_skt.send(username.encode('utf-8'))

def receive_msg():
    while True:
        try:
            message = clint_skt.recv(1024).decode('utf-8')
            print(message)
        except:
            print("connection closed")
            clint_skt.close()
            break 
        
def send_msg():
    while True:
        msg= input()
        clint_skt.send(msg.encode('utf'))           
recv_thrd = threading.Thread(target= receive_msg)        
recv_thrd.start()

send_thread = threading.Thread(target= send_msg)
send_thread.start()