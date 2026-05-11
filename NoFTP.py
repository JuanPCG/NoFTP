import socket
import time
puerto = 2120
contra = True
actual = "/"
msg    = "Hola, buenas tardes, bienvenido a mi servidor super epico de FTP totalmente real NO FAKE (Sin virus)"

servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind(("0.0.0.0", puerto))
servidor.listen(1)


datos_ip = ""
datos_puerto = 0

def manejar_port(comando):
	global datos_ip, datos_puerto
	partes = comando.replace("PORT ", "").split(",")
	datos_ip = ".".join(partes[:4])
	datos_puerto = int(partes[4]) * 256 + int(partes[5])
	return b"200 PORT command successful.\r\n"


def enviar_listado():
	global datos_ip, datos_puerto
	print(f"Enviando archivos a {datos_ip}:{datos_puerto}")
	try:
		sock_datos = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
		sock_datos.connect((datos_ip, datos_puerto))
		lista = b"-rw-rw-rw-   1 owner    group          42 May 11 12:00 NoFTP.py\r\n"
		sock_datos.send(lista)
		sock_datos.close()
		return True
	except Exception as e:
		print(f"Error enviando datos: {e}")
		return False



def peticion(datos):
	print(datos)
	match datos:
		case 'AUTH TLS':
			print("Rechazando TLS")
			return b'504 Security mechanism not supported.\r\n'
		case 'AUTH SSL':
			print("Rechazando SSL")
			return b'504 Security mechanism not supported.\r\n'
		case 'PWD':
			return f'257 "{actual}" is the current directory\r\n'.encode()
		case 'TYPE I':
			return b"200 Type set to I\r\n"
	if datos.startswith("USER") or datos.startswith("PASS"):
		if input("Aceptar? (S/N) ").lower()[0] == "s":
			if contra and not datos.startswith("PASS"):
				return b"331 Please specify the password.\r\n"
			else:
				return b"230 Login successful.\r\n"
		else:
			print("Rechazado")
			return b"530 Login incorrect.\r\n"


	if datos.startswith("PASV"):
		return b"502 Passive mode not implemented.\r\n"

	if datos.startswith("PORT"):
		return manejar_port(datos)

	# AL FINAL RECHAZA SI NO
	return False

while True:
	cliente, a = servidor.accept()

	try:
		cliente.send(f"220 {msg}\r\n".encode())
		while True:
			datos = cliente.recv(1024).decode().strip()

			if datos.startswith("LIST"):
				cliente.send(b"150 File status okay; about to open data connection.\r\n")
				if enviar_listado():
					cliente.send(b"226 Closing data connection.\r\n")
				else:
					cliente.send(b"425 Can't open data connection.\r\n")
			pass

			respuesta = peticion(datos)
			if respuesta == False:
				cliente.send(b"error\r\n")
			else:
				cliente.send(respuesta)
	except Exception as e:
		print(e)
