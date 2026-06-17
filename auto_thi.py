# -*- coding: utf8 -*-
import requests, pickle
import getpass
import threading
import os
import io
import time
from bs4 import BeautifulSoup
import sqlite3
import json
from requests_toolbelt.utils import dump
import random
# import cx_Oracle
import time
import os
from dotenv import load_dotenv
#requests.packages.urllib3.util.ssl_.DEFAULT_CIPHERS += ':HIGH:!DH:!aNULL'

#connect('csdl2', '123456', '10.56.16.27:1521/csdl2db')
# kết nối database oralce
# db_acc = 'csdl2'
# db_pass = '123456'
# db_host = '10.56.16.27:1521/csdl2db'
# kết nối database sqliet
# Load config từ file .env
load_dotenv()
username = os.getenv('username')
password = os.getenv('password')
cuoc_thi_id = os.getenv('cuoc_thi_id')

p = os.getcwd()
bd = os.path.join(p, r'udfn.db')
db_conn = sqlite3.connect(bd)
c = db_conn.cursor()
c.execute(
            """
            CREATE TABLE if not exists quiz (
            idch TEXT,
            ques TEXT ,
            ans TEXT ,
            dapan TEXT,
            type_code TEXT,
            qlevel TEXT,
            folderid TEXT,
            title TEXT,
            maintitle TEXT
             );
            """
        )
db_conn.commit()
session = requests.session()
print("TRẮC NGHIỆM ELEARNING")
global numquez
global firstlogin
global numnew
global app_token
numquez=0
numnew=0

def get_total_db_count():
    c = db_conn.cursor()
    c.execute("SELECT COUNT(*) FROM quiz")
    return c.fetchone()[0]

def debug_structure(label, data, depth=2):
    def _summarize(obj, d):
        if obj is None:
            return None
        if isinstance(obj, (str, int, float, bool)):
            return obj
        if d == 0:
            return f'<{type(obj).__name__}>'
        if isinstance(obj, dict):
            return {k: _summarize(v, d-1) for k, v in obj.items()}
        if isinstance(obj, list):
            return [_summarize(obj[0], d-1), f'...({len(obj)} items)'] if obj else []
        return f'<{type(obj).__name__}>'
    print(f'[DEBUG] {label}:', json.dumps(_summarize(data, depth), ensure_ascii=False, indent=2))

def getDapAn (aj):

    list_DapAn = []

    list_Dethi=aj['deThiContent']
    if len(aj['baiLam'])==0:
            return list_DapAn
    for index, de in enumerate(list_Dethi):
        id_bailam = '_' + str(index)
        if id_bailam in aj['baiLam']:
            bailam = aj['baiLam'][id_bailam]
        else :
            id_bailam = 'r_' + str(index)
            bailam = aj['baiLam'].get(id_bailam)
        if not bailam:
            continue
        ans = []
        for b in bailam:
            if 'a' in b:
                if b.get('a') != None:
                    ans.append(b['a'])
                else:
                    ans.append('0')

        dap = {
        "id": de['id'],
        "type": de['type_code_text'],
        "level": de['level_code_text'],
        "answers": ans
        }
        list_DapAn.append(dap)
    return list_DapAn

def hienthicauhoi(dethi1,chn):
    ques=dethi1['content']
    loai=dethi1['type_name']
    print("Câu hỏi "+str(chn)+": "+ques+" ("+loai+")")
    answers=dethi1['answers']
    ann=0
    ch='A'
    for answ in answers:
        an=answ['content']
        print(ch+". "+an)
        ann+=1
        ch = chr(ord(ch) + 1) 
    groupno=dethi1['nhom']
def calcudapan(dethi1):
    idch=dethi1['id']
    # xử lý bằng sqlite
    c = db_conn.cursor()
    sql = "SELECT * FROM quiz where idch = ?"
    ic = (idch, )
    c.execute(sql,ic)
    row=c.fetchall()

    # xử lý trên oracle
    #conn = cx_Oracle.connect(db_acc, db_pass, db_host)
    #cur = conn.cursor()
    #sql = "SELECT * FROM quiz where idch = :id"
    #cur.execute(sql, id = idch)    
    #row=cur.fetchall()

    
    if len(row)==0:
        return False
    data=row
    andb=data[0][2]
    andb=json.loads(andb)
    # for a in andb:
    #     a1=a['content']
    dapandb=data[0][3]
    dapandb=json.loads(dapandb)
    # ques=dethi1['content']
    answers=dethi1['answers']
    # ann=0
    dapan=[]
    for answ in answers:
        # an=answ['content']
        if answ in andb:    
            i=andb.index(answ)
        else :
            i = 1
        di=dapandb[i]
        dapan.append(di)
    # groupno=dethi1['nhom']
    return (dapan)
def indapan(a):
    b = [i for i, x in enumerate(a) if x == 1]
    ch='A'
    print ("Dap an",end =":")
    for i in b:
        ch = chr(ord(ch) + i)
        print(ch,end =",")
    print("")
#LOGIN
def checklogin():
    global firstlogin
    try:
        with open('esession', 'rb') as f:
            session.cookies.update(pickle.load(f))
        cookies=session.cookies.get_dict()
        if "app_token" in cookies and firstlogin !=1:
            app_token=cookies['app_token']
            return app_token
        else:
            firstlogin += 1
            return login()
    except:
        return login()
def login():

    burp0_url = "https://elearning.vnpt.vn:443/security/ssoVNPT"
    burp0_headers = {"Sec-Ch-Ua": "\"Not_A Brand\";v=\"99\", \"Google Chrome\";v=\"109\", \"Chromium\";v=\"109\"", "Sec-Ch-Ua-Mobile": "?0", "Sec-Ch-Ua-Platform": "\"Windows\"", "Upgrade-Insecure-Requests": "1", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36", "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9", "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-User": "?1", "Sec-Fetch-Dest": "document", "Referer": "https://elearning.vnpt.vn/", "Accept-Encoding": "gzip, deflate", "Accept-Language": "en-US,en;q=0.9,vi;q=0.8,en-GB;q=0.7", "Connection": "close"}
    session.get(burp0_url, headers=burp0_headers)
    response=session.get(burp0_url, headers=burp0_headers, verify=False)
    az=response.content
    az=az.decode("utf-8") 
    a=az.splitlines()
    m1 = [match for match in a if "execution" in match]
    b=m1[0].split()
    m2 = [match for match in b if "value=" in match]
    x = m2[0].replace("value=", "")
    execu = x.replace('"', '')
    
    
    m1 = [match for match in a if 'name="lt"' in match]
    b=m1[0].split()
    m2 = [match for match in b if "value=" in match]
    x = m2[0].replace("value=", "")
    lt = x.replace('"', '')
    
    a=az.split()
    m2 = [match for match in a if "action=" in match]
    x = m2[0].replace("action=", "")
    url = x.replace('"', '')
    trytime=0
    while trytime < 3:
        #username = input("Nhập username Elearning: ") 
        # password = input("Passsword: ") 
        #password = getpass.getpass('Password:')
        
        burp0_url = "https://id.vnpt.com.vn:443"+url
        burp0_headers = {"Connection": "close", "Cache-Control": "max-age=0", "Upgrade-Insecure-Requests": "1", "Origin": "https://id.vnpt.com.vn", "Content-Type": "application/x-www-form-urlencoded", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/88.0.4324.190 Safari/537.36", "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9", "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-User": "?1", "Sec-Fetch-Dest": "document", "Referer": "https://id.vnpt.com.vn"+url, "Accept-Encoding": "gzip, deflate", "Accept-Language": "en-US,en;q=0.9"}
        burp0_data = {"username": username, "password": password, "lt": lt, "execution": execu, "_eventId": "submit"}
        response=session.post(burp0_url, headers=burp0_headers, data=burp0_data)
        
        
        az=response.content
        ah=response.headers
        az=az.decode("utf-8") 
        a=az.splitlines()
        m1 = [match for match in a if 'id="msg" class="errors"' in match]
        if len(m1)>0:
            print('SAI USER/PASS. VUI LÒNG KIỂM TRA LẠI')
        else:
            break
        trytime=trytime+1
        if trytime==3:
            print("SAI USER/PASS QUÁ 3 LẦN. BYE BYE")
            exit()
    a=az.splitlines()
    m1 = [match for match in a if "execution" in match]
    b=m1[0].split()
    m2 = [match for match in b if "value=" in match]
    x = m2[0].replace("value=", "")
    execu = x.replace('"', '')
    trytime=0
    while trytime < 3:
        otp = input("Enter OTP: ") 
        burp0_url = "https://id.vnpt.com.vn:443"+url
        burp0_headers = {"Connection": "close", "Cache-Control": "max-age=0", "Upgrade-Insecure-Requests": "1", "Origin": "https://id.vnpt.com.vn", "Content-Type": "application/x-www-form-urlencoded", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/87.0.4280.88 Safari/537.36", "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9", "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-User": "?1", "Sec-Fetch-Dest": "document", "Referer": "https://id.vnpt.com.vn:443"+url, "Accept-Encoding": "gzip, deflate", "Accept-Language": "vi-VN,vi;q=0.9,fr-FR;q=0.8,fr;q=0.7,en-US;q=0.6,en;q=0.5"}
        burp0_data = {"validate_pass_otp": otp, "lt": '', "execution": execu, "_eventId": "submit"}
        response=session.post(burp0_url, headers=burp0_headers, data=burp0_data)
        az=response.content
        az=az.decode("utf-8") 
        a=az.splitlines()
        m1 = [match for match in a if 'passOtpError' in match]
        if len(m1)>0:
            print('SAI OTP. VUI LÒNG KIỂM TRA LẠI')
        else:
            cookies=session.cookies.get_dict()
            if "app_token" in cookies:
                app_token=cookies['app_token']
                break
            else:
                print('SAI OTP. VUI LÒNG KIỂM TRA LẠI')
        trytime=trytime+1
        if trytime==3:
            print("SAI OTP QUÁ 3 LẦN. BYE BYE")
            exit()
    with open('esession', 'wb') as f:
        pickle.dump(session.cookies, f)
    return app_token

def dotn2(vong_thi_id,cuoc_thi_id,userId,app_token):
    global numquez
    global numnew
    numquez=0
    numnew=0
    burp0_url = "https://elearning.vnpt.vn:443/service/cuocthi/doQuiz?cuocThiId="+cuoc_thi_id
    burp0_headers = {"Sec-Ch-Ua": "\"Not_A Brand\";v=\"99\", \"Google Chrome\";v=\"109\", \"Chromium\";v=\"109\"", "Accept": "*/*", "X-Requested-With": "XMLHttpRequest", "Sec-Ch-Ua-Mobile": "?0", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36", "Sec-Ch-Ua-Platform": "\"Windows\"", "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty", "Referer": "", "Accept-Encoding": "gzip, deflate", "Accept-Language": "en-US,en;q=0.9,vi;q=0.8,en-GB;q=0.7", "Connection": "close"}
    session.get(burp0_url, headers=burp0_headers)
    burp0_url = "https://elearning.vnpt.vn:443/?call=module.coc.learner.initStartBaiThi&vongThiId="+vong_thi_id+"&userId="+userId
    burp0_headers = {"Sec-Ch-Ua": "\"Not_A Brand\";v=\"99\", \"Google Chrome\";v=\"109\", \"Chromium\";v=\"109\"", "Accept": "*/*", "X-Requested-With": "XMLHttpRequest", "Sec-Ch-Ua-Mobile": "?0", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36", "Apptoken": app_token, "Sec-Ch-Ua-Platform": "\"Windows\"", "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty", "Referer": "https://elearning.vnpt.vn/cuocthi/doQuiz?id=63eb3bd2748e7fsg&vongThiId=63eb3bd277d87a0f&cid=&auto=1", "Accept-Encoding": "gzip, deflate", "Accept-Language": "en-US,en;q=0.9,vi;q=0.8,en-GB;q=0.7", "Connection": "close"}
    response=session.get(burp0_url, headers=burp0_headers)
    burp0_url = "https://elearning.vnpt.vn:443/?call=module.coc.learner.startBaiThi&vongThiId="+vong_thi_id+"&courseId=&userId="+userId
    burp0_headers = {"Sec-Ch-Ua": "\"Not_A Brand\";v=\"99\", \"Google Chrome\";v=\"109\", \"Chromium\";v=\"109\"", "Accept": "*/*", "X-Requested-With": "XMLHttpRequest", "Sec-Ch-Ua-Mobile": "?0", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36", "Apptoken": app_token, "Sec-Ch-Ua-Platform": "\"Windows\"", "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty", "Referer": "https://elearning.vnpt.vn/cuocthi/doQuiz?id=63eb3bd2748e7fsg&vongThiId=63eb3bd277d87a0f&cid=&auto=1", "Accept-Encoding": "gzip, deflate", "Accept-Language": "en-US,en;q=0.9,vi;q=0.8,en-GB;q=0.7", "Connection": "close"}
    response=session.get(burp0_url, headers=burp0_headers)
    az=response.content
    az=az.decode("utf-8") 
    aj=json.loads(az)
    debug_structure('startBaiThi response', aj)
    suss=aj['success']
    if suss!=True:
        print(aj)
        return False
    dethi=aj['deThiContent']
    idbaikt=aj['baiThiId']
    vt=aj['vongThi']
    tvt=vt['duration_minute']
    sch=vt['so_cau_hoi']
    chn=1
    ndapan=0
    nunkn=0
    print ("Bạn đã bắt đầu bài kiểm tra, có "+str(sch)+" câu hỏi, bạn cần hoàn thành trong "+str(tvt)+" phút.")
    f = input("Các câu không có đáp án => nhập 1: auto trả lời; nhập 2: manual trả lời ")
    i = 0
    Listquiznone = []
    for dethi1 in dethi:
        time.sleep(1)
        i = i+1
        hienthicauhoi(dethi1,chn)
        a=calcudapan(dethi1)
        if a!=False:
            indapan(a)
            ndapan+=1
            dapan=a
        elif  f == str(2):
            rankq = [1, 0, 0, 0, 0, 0]
            chonkq = input("nhập câu trả lời: \n")
            if chonkq.rfind('a') != -1:
            # Xử lý cho trường hợp argument = 1
                rankq[0] = 1
            if chonkq.rfind('b') != -1:
            # Xử lý cho trường hợp argument = 2
                rankq[1] = 1
            if chonkq.rfind('c') != -1:
            # Xử lý cho trường hợp argument = 2
                rankq[2] = 1
            if chonkq.rfind('d') != -1:
            # Xử lý cho trường hợp argument = 2
                rankq[3] = 1
            if chonkq.rfind('e') != -1:
            # Xử lý cho trường hợp argument = 2
                rankq[4] = 1
            if chonkq.rfind('f') != -1:
                # Xử lý cho trường hợp không khớp với bất kỳ trường hợp nào
                rankq[5] = 1
            
            # random.shuffle(rankq)
            # print ("Không tìm thấy đáp án trong db. Chọn random đáp án.",end="")
            indapan(rankq)
            nunkn+=1
            dapan=rankq
        elif f == str(1):
            Listquiznone.append(i)
            rankq = [1, 0, 0, 0, 0, 0]            
            print ("Không tìm thấy đáp án trong db. Chọn random đáp án.",end="")
            indapan(rankq)
            nunkn+=1
            dapan=rankq
        
        groupno=dethi1['nhom']
        chnn=chn-1
        burp0_url = "https://elearning.vnpt.vn:443/?call=module.coc.learner.saveAnswer"
        burp0_headers = {"Sec-Ch-Ua": "\"Not_A Brand\";v=\"99\", \"Google Chrome\";v=\"109\", \"Chromium\";v=\"109\"", "Sec-Ch-Ua-Mobile": "?0", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36", "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8", "Accept": "application/json, text/javascript, */*; q=0.01", "X-Requested-With": "XMLHttpRequest", "Apptoken": app_token, "Sec-Ch-Ua-Platform": "\"Windows\"", "Origin": "https://elearning.vnpt.vn", "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty", "Referer": "https://elearning.vnpt.vn/cuocthi/doQuiz?id=63eb3bd2748e7fsg&vongThiId=63eb3bd277d87a0f&cid=&auto=1", "Accept-Encoding": "gzip, deflate", "Accept-Language": "en-US,en;q=0.9,vi;q=0.8,en-GB;q=0.7", "Connection": "close"}
        burp0_data = {"cuocThiId": cuoc_thi_id, "vongThiId": vong_thi_id, "baiThiId": idbaikt, "questionNo": chnn, "answer[0][u]": "0", "answer[1][u]": "1", "answer[2][u]": "0", "userId": userId}		
        ix=0
        for d in dapan:
            burp0_data['answer['+str(ix)+'][u]'] = str(d)
            ix+=1
        session.post(burp0_url, headers=burp0_headers, data=burp0_data)
        chn+=1
    print("\ncác câu hỏi không biết đáp án là: ")  
    print(Listquiznone)  
    print ("\nChỉ biết đáp án của "+str(ndapan)+"/"+str(chn-1)+" câu hỏi. Bạn chắc chắn submit bài thi?\n1.Yes\n2.No\n(Nếu bạn thoát khỏi chương trình tại đây, login vào web Elearning để làm và submit trên web)")
    while True:
        val3 = input("Enter your choose: ")
        if val3==str(1):			
            burp0_url = "https://elearning.vnpt.vn:443/cuocthi/doQuiz?call=module.coc.learner.submitBaiThi"
            burp0_headers = {"Sec-Ch-Ua": "\"Not_A Brand\";v=\"99\", \"Google Chrome\";v=\"109\", \"Chromium\";v=\"109\"", "Sec-Ch-Ua-Mobile": "?0", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36", "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8", "Accept": "*/*", "X-Requested-With": "XMLHttpRequest", "Apptoken": app_token, "Sec-Ch-Ua-Platform": "\"Windows\"", "Origin": "https://elearning.vnpt.vn", "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty", "Referer": "", "Accept-Encoding": "gzip, deflate", "Accept-Language": "en-US,en;q=0.9,vi;q=0.8,en-GB;q=0.7", "Connection": "close"}
            burp0_data = {"cuocThiId": cuoc_thi_id, "vongThiId": vong_thi_id, "baiThiId": idbaikt, "courseId": '', "userId": userId}

            session.post(burp0_url, headers=burp0_headers, data=burp0_data)
            diemthi=dockq2(idbaikt,vong_thi_id,cuoc_thi_id)
            total = get_total_db_count()
            if numnew !=0:
                print(f"Đã thêm vào {numnew} câu mới vào DB. Tổng số câu hiện có trong DB: {total}")
            else:
                print(f"Không có câu mới. Tổng số câu hiện có trong DB: {total}")
            print("Đã hoàn thành bài kiểm tra. Điểm của bạn: "+str(diemthi))
            break
        elif val3==str(2):
            break
        else:
            print("Vui lòng nhập đúng giá trị 0 hoặc 1")
def dockq2(baiThiId,vong_thi_id,cuoc_thi_id):
    maintitle=""
    title=""
    burp0_url = "https://elearning.vnpt.vn:443/?call=module.coc.learner.getResult&baiThiId="+baiThiId+"&vongThiId="+vong_thi_id+"&cuocThiId="+cuoc_thi_id
    burp0_headers = {"Sec-Ch-Ua": "\"Not_A Brand\";v=\"99\", \"Google Chrome\";v=\"109\", \"Chromium\";v=\"109\"", "Sec-Ch-Ua-Mobile": "?0", "Sec-Ch-Ua-Platform": "\"Windows\"", "Upgrade-Insecure-Requests": "1", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36", "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9", "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-User": "?1", "Sec-Fetch-Dest": "document", "Referer": burp0_url, "Accept-Encoding": "gzip, deflate", "Accept-Language": "en-US,en;q=0.9,vi;q=0.8,en-GB;q=0.7", "Connection": "close"}
    response=session.get(burp0_url, headers=burp0_headers)
    az=response.content
    az=response.content 
    aj=json.loads(az)
    debug_structure('getResult response', aj)
    dapan=aj['dapAn']
    if len(dapan) == 0:
        # API mới: đáp án nằm trong baiThiDetail.dap_an (JSON string)
        try:
            dap_an_str = aj.get('baiThiDetail', {}).get('dap_an', '[]')
            dapan = json.loads(dap_an_str) if dap_an_str else []
            if dapan:
                print(f"[INFO] Đọc đáp án từ baiThiDetail.dap_an: {len(dapan)} câu")
        except Exception as e:
            print(f"[WARN] Không đọc được baiThiDetail.dap_an: {e}")
    if len(dapan) == 0:
        dapan = getDapAn(aj)
    dethi=aj['deThiContent']
    diem=aj['baiThiDiem']
    
    val=[]
    global numquez
    global numnew
    for dapan1 in dapan:
        numquez+=1
        idch=dapan1['id']
        # xử lý trên qsliet
        c = db_conn.cursor()
        sql = "SELECT COUNT(*) FROM quiz where idch = ?"
        ic = (idch, )
        c.execute(sql,ic)
        result = c.fetchone()
        number_of_rows=result[0]
        if number_of_rows==0:
            type_code=dapan1['type']
            qlevel=dapan1['level']
            dapan_json=json.dumps(dapan1['answers'])  # đổi tên tránh ghi đè biến dapan
            dt_list=list(filter(lambda dethi: dethi['id'] == idch, dethi))
            if not dt_list:
                continue
            dt=dt_list[0]
            ques=dt['content']
            ans=json.dumps(dt['answers'])
            folderid=dt['folder_id']
            info=(idch, ques, ans, dapan_json, type_code, folderid, qlevel, title, maintitle)
            val.append(info)
            numnew+=1
    sql = "INSERT INTO quiz (idch, ques, ans, dapan, type_code, folderid, qlevel, title, maintitle) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
    c = db_conn.cursor()
    c.executemany(sql, val)
    db_conn.commit()
    
    return diem
def getkq2(ifo):
    global numquez
    global numnew
    numquez=0
    numnew=0
    listDeThiDiemUser=ifo['data']['listDeThiDiemUser']
    if len(listDeThiDiemUser):
        for x in listDeThiDiemUser:
            baiThiId=x['id']
            vong_thi_id=x['vong_thi_id']
            cuoc_thi_id=x['cuoc_thi_id']
            dockq2(baiThiId,vong_thi_id,cuoc_thi_id)
    else: 
        print("Bạn chưa làm bài thi này! không có kết quả để đọc")
    total = get_total_db_count()
    print(f"Tìm thấy {numquez} câu hỏi. Trong đó {numnew} câu mới thêm vào DB. Tổng số câu hiện có trong DB: {total}")
def dothing2(app_token):
    try:
        burp0_url = "https://elearning.vnpt.vn:443/service/user/getUserInformation"
        burp0_headers = {"Sec-Ch-Ua": "\"Not_A Brand\";v=\"99\", \"Google Chrome\";v=\"109\", \"Chromium\";v=\"109\"", "Accept": "*/*", "X-Requested-With": "XMLHttpRequest", "Sec-Ch-Ua-Mobile": "?0", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36", "Apptoken": app_token, "Sec-Ch-Ua-Platform": "\"Windows\"", "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty", "Referer": "https://elearning.vnpt.vn/cuocthi/join?id=63eb3bd2748e7fsg&alias=bai-on-khao-sat-thang-22023-an-ninh-mang-qtcdsl-qtht-lap-trinh-ttcntt", "Accept-Encoding": "gzip, deflate", "Accept-Language": "en-US,en;q=0.9,vi;q=0.8,en-GB;q=0.7", "Connection": "close"}
        response=session.get(burp0_url, headers=burp0_headers)
        az=response.content
        uifo=json.loads(az)
        debug_structure('getUserInformation response', uifo)
        profile = uifo['data']['userProfile']
        userId = profile.get('user_id') or profile.get('userId') or profile.get('id') or profile.get('username')
        if not userId:
            print("[DEBUG] Full response:", json.dumps(uifo, ensure_ascii=False, indent=2))
            raise KeyError("Không tìm thấy user_id trong response")
    except Exception as e:
        print("Session đã hết hiệu lực, mời login lại. Lỗi:", e)
        if os.path.exists('esession'):
            os.remove('esession')
        main()
    while True:
        try:
            #cuoc_thi_id='645eef1f0198f5ft'
            #cuoc_thi_id=input("mời bạn nhập cuoc_thi_id (vd: 645eef1f0198f5ft)\n")
            burp0_url = "https://elearning.vnpt.vn/service/cuocthi/doQuiz?cuocThiId="+cuoc_thi_id
            burp0_headers = {"Sec-Ch-Ua": "\"Not_A Brand\";v=\"99\", \"Google Chrome\";v=\"109\", \"Chromium\";v=\"109\"", "Accept": "*/*", "X-Requested-With": "XMLHttpRequest", "Sec-Ch-Ua-Mobile": "?0", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36", "Sec-Ch-Ua-Platform": "\"Windows\"", "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty", "Referer": "https://elearning.vnpt.vn/cuocthi/detail?id=645ded7d5783410p", "Accept-Encoding": "gzip, deflate", "Accept-Language": "en-US,en;q=0.9,vi;q=0.8,en-GB;q=0.7", "Connection": "close"}
            response=session.get(burp0_url, headers=burp0_headers)
            az=response.content
            ifo=json.loads(az)
            debug_structure('doQuiz response', ifo)
            course_alias=ifo['data']['alias']
            burp0_url = "https://elearning.vnpt.vn/service/cuocthi/join?cuocThiId="+cuoc_thi_id+"&alias="+course_alias
            
            burp0_headers = {"Sec-Ch-Ua": "\"Not_A Brand\";v=\"99\", \"Google Chrome\";v=\"109\", \"Chromium\";v=\"109\"", "Sec-Ch-Ua-Mobile": "?0", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36", "Sec-Ch-Ua-Platform": "\"Windows\"", "Accept": "*/*", "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "no-cors", "Sec-Fetch-Dest": "script", "Referer": "https://elearning.vnpt.vn/cuocthi/join?id=63eb3bd2748e7fsg&alias=bai-on-khao-sat-thang-22023-an-ninh-mang-qtcdsl-qtht-lap-trinh-ttcntt", "Accept-Encoding": "gzip, deflate", "Accept-Language": "en-US,en;q=0.9,vi;q=0.8,en-GB;q=0.7", "Connection": "close"}
            response=session.get(burp0_url, headers=burp0_headers)
            az=response.content
            ifo=json.loads(az)
            debug_structure('join response', ifo)
            vong_thi_id=ifo['data']['cuocthiVongThi']['id']
            break
        except:
            print("Không tìm thấy vòng thi này, vui lòng kiểm tra lại ID vòng thi\nChọn bất cứ ký tự nào để nhập lại ID khác\nChọn 0 để thoát")
            val3 = input("Enter your choose: ")
            if val3==str(0):
                break
    while True:
        print("Vui lòng chọn:\n1.Đọc kết quả các bài đã làm\n2.Làm bài trặc nghiệm mới\n3.Kiểm tra tổng số câu hỏi trong database\nChọn 0 để thoát")
        val2 = input("Enter your choose: ")
        if val2==str(0):
            break
        elif val2==str(1):

            getkq2(ifo)
            input("Press any key to continue...")
        elif val2==str(2):
            # cuoc_thi_id = input("cuoc_thi_id \n")
            # cuoc_thi_id = "645eef1f0198f5ft"
            # vong_thi_id = input("vong_thi_id \n")
            # vong_thi_id = "645eef1f0394fmdk"

            dotn2(vong_thi_id,cuoc_thi_id,userId,app_token)
            input("Press any key to continue...")
        elif val2==str(3):
            total = get_total_db_count()
            print(f"Tổng số câu hỏi hiện có trong database: {total} câu")
            input("Press any key to continue...")
        else:
            print("Vui lòng nhập đúng 1, 2, 3 hoặc 0")
def main():
    global firstlogin
    firstlogin = 1
    app_token=checklogin()
    dothing2(app_token)
    print('Finis.')
if __name__ == '__main__':
    main()
