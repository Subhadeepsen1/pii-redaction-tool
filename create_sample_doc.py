import os
from docx import Document

def create_doc():
    doc = Document()
    doc.add_heading('Ticket Log', 0)

    doc.add_paragraph('Rashi Patil: John Doe')
    doc.add_paragraph('rashhi.patil@gmail.com: john.doe@example.com')
    doc.add_paragraph('Rohan Dey: Peter Parker')
    doc.add_paragraph('rohan.dey@gmail.com: peter.parker@example.com')
    doc.add_paragraph('+91 9876543210: +91 1234567645')

    doc.add_heading('Red Herring Prospectus Data', level=1)
    
    doc.add_paragraph('Company: KSH INTERNATIONAL LIMITED')
    doc.add_paragraph('CORPORATE IDENTITY NUMBER: U28129PN1979PLC141032')
    doc.add_paragraph('Registered Office: 11/3, 11/4 and 11/5 Village Birdewadi Chakan Taluka - Khed Pune - 410 501 Maharashtra, India')
    doc.add_paragraph('201, Tower 2, Montreal Business Centre, Off Pallod Farms, Baner Pune - 411 045 Maharashtra, India')
    doc.add_paragraph('Contact Person: Sarthak Malvadkar, Company Secretary and Compliance Officer')
    doc.add_paragraph('E-mail and Telephone: Email: cs.connect@kshinternational.com Telephone: +91 20 45053237')
    doc.add_paragraph('Website: www.kshinternational.com')
    
    doc.add_heading('Promoter Selling Shareholders', level=2)
    doc.add_paragraph('Kushal Subbayya Hegde')
    doc.add_paragraph('Pushpa Kushal Hegde')
    doc.add_paragraph('Rajesh Kushal Hegde')
    doc.add_paragraph('Rohit Kushal Hegde')
    
    doc.add_heading('Book Running Lead Managers', level=2)
    doc.add_paragraph('Nuvama Wealth Management Limited, Contact Person: Lokesh Shah / Soumyav Sarkar, Email: ksh.ipo@nuvama.com, Telephone: +91 22 4009 4400')
    doc.add_paragraph('ICICI Securities Limited, Contact Person: Kishan Rastogi / Abhijit Diwan, Email: ksh@icicisecurities.com, Telephone: +91 22 6807 7100')
    
    doc.add_heading('Registrar to the Offer', level=2)
    doc.add_paragraph('MUFG Intime India Private Limited, Contact Person: Shanti Gopalakrishnan, Telephone: +91 81081 14949, Email: kshinternational.ipo@in.mpms.mufg.com')

    doc.add_heading('Customer Details (For Redaction Evaluation)', level=1)
    doc.add_paragraph('Order ID: TICKET-7890123')
    doc.add_paragraph('User IP address: 192.168.1.104')
    doc.add_paragraph('Date of Birth: 1990-05-15')
    doc.add_paragraph('SSN: 123-456-7890')
    doc.add_paragraph('Credit Card: 4532 1234 5678 9012')
    doc.add_paragraph('Mailing address: 123 Fake Street, Springfield, IL 62701')

    doc.save('ticket_log.docx')
    print("Created ticket_log.docx with Red Herring Prospectus data")

if __name__ == '__main__':
    create_doc()
