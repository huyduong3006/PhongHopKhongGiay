from cryptography.fernet import Fernet  

class Security:
    def encrypt(self,token, source):
        first = Fernet(token)
        theToken = first.encrypt(source)
        return theToken
    def decrypt(self,token, source):
        first = Fernet(token)
        theToken = first.decrypt(source)
        theToken = theToken.decode("utf-8")
        return theToken
if __name__=='__main__':
    security = Security()
    theKey = b'_QFWyLYQ36KhUJImTLKegRW1RB_ZkALFVCIPTyV76Vw='
    token = security.encrypt(theKey,b'123456')
    print(token)
    _pass = security.decrypt(theKey,token)
    print(_pass)