import socket # import python sockrt modules

import select # used to handel and connect multiple clients at once


Host = "127.0.0.1"   
port = 1234

srvr_sockt= socket.socket(socket.AF_INET,socket.SOCK_STREAM)
#AF_INET -> IPv 4 connection
#SOCK_STREAM -> tcp connection establishment
srvr_sockt.bind((Host,port)) # bind function to used to bind socket of server with port and ip addr.
srvr_sockt.listen()# start listening incoming requestso on port 23457 and ip as above 
print(f"server started on {Host}:{port}") # just displayu server status
socket_list= [srvr_sockt]
clints={} # dictionary to store client user names

def broadcast(sender_socket,message):
    for client_socket in clints:
        if client_socket != sender_socket:
            try:
                client_socket.send(message)
            except:  # client crash 
                client_socket.close() # then close socket 
                socket_list.remove(client_socket) # and remove socket from list 
                del clints[client_socket]  # delete from dictionary
                
while True: # server  runs forever
    read_sockets,_, exception_socket = select.select(socket_list,[],socket_list) # read_socket -> here new socket connected with select module,, exception->socket means socket error  
    for notified_skt in read_sockets:
        if notified_skt == srvr_sockt:
            client_sockt,client_addr= srvr_sockt.accept()  
            socket_list.append(client_sockt)    
            username = client_sockt.recv(1024).decode('utf-8')
            clints[client_sockt]= username  
            print(f"New conection from {client_addr},username:{username}")
            broadcast(client_sockt,f"{username} Hey guyzz Dishants here join the chat nowww!\n".encode('utf-8'))
        else:
            try:
                message= notified_skt.recv(1024)
                if not message:
                    raise Exception("Disconnectedd !!")
                
                username = clints[notified_skt]
                full_msg=f"{username}: {message.decode('utf-8')}"
                print(full_msg)
            except:
                username =clints[notified_skt]    
                print(f"{username}disconnected")
                socket_list.remove(notified_skt)
                del clints[notified_skt]
                broadcast(notified_skt,f"{username}left the chat\n".encode('utf-8'))
        
        for notified_socket in exception_socket:
            socket_list.remove(notified_socket)  
            del clints[notified_skt]      