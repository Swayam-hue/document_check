import os
import random
from faker import Faker
from dotenv import load_dotenv
import google.generativeai as genai
from docx import Document
from fpdf import FPDF

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('models/gemini-2.0-flash')
fake = Faker('en_IN')

DOCUMENT_TEMPLATES = {
    "vendor_invoice": {
        "prompt": """
        Generate the full text for a detailed vendor invoice for Kochi Metro (KMRL). The document should be at least 250 words.
        - Vendor Name: {company}
        - Vendor Address: {address}
        - Invoice Number: INV-{invoice_id}
        - Purchase Order (PO) Number: PO-{po_id}
        - Invoice Date: {date}
        - Due Date: {due_date} (State clearly: 'Payment is due within 30 days, by {due_date}')
        
        - Bill To:
          Accounts Payable Department
          Kochi Metro Rail Limited
          4th Floor, JLN Metro Station
          Kaloor, Kochi - 682017
        
        - Itemized List of Goods/Services: Create a markdown table with columns (Item No., Description, Quantity, Unit Price, Total Price). Include at least 4-5 different items, such as 'CAT-6 Ethernet Cable (305m box)', '16-Port Gigabit Switch', 'IP Camera Mounting Brackets', and 'UPS Power Backup Unit'. Calculate the subtotal.
        
        - Taxes: Add a line for GST @ 18%.
        - Grand Total: Calculate the final amount.
        
        - Notes Section: Add a note stating: 'All goods delivered as per PO-{po_id}. For any queries regarding this invoice, please contact {name} at {phone_number}.'
        - Bank Details for Payment: Include fictional bank name, account number, and IFSC code.
        The tone should be formal and professional.
        """,
        "department": "Finance"
    },
    "safety_circular": {
        "prompt": """
        Create a detailed, multi-part internal safety circular for all KMRL Operations & Maintenance staff. The document should be around 400 words.
        - Circular No: SAF-{random_int}/KMRL/{year}
        - Date: {date}
        - From: {name}, Chief Safety Officer
        - Subject: MANDATORY UPDATE: Revised Safety Protocols for Working at Heights on Viaducts
        
        The circular must have the following distinct sections:
        1.  **Introduction:** Briefly state the purpose of the circular, emphasizing KMRL's commitment to personnel safety.
        2.  **Background & Risk Assessment:** Explain why this update is necessary. Mention recent near-miss incidents (fictional) during routine maintenance near the viaduct railings. Highlight the specific risks, such as high winds and equipment slippage.
        3.  **Revised Mandatory Protocols:** Provide a numbered list of at least 5 detailed new rules. These should include things like 'A two-person team is now mandatory for all viaduct-level work,' 'Full-body safety harnesses (Model 3M-2B) must be worn and double-latched at all times,' and 'A new 'Permit to Work' must be digitally signed off by the shift supervisor before commencing work.'
        4.  **Action Required & Deadline:** State that all relevant staff must complete a mandatory e-learning module on the new protocols via the employee portal. The deadline for completion is {deadline_date}. Failure to comply will result in revocation of viaduct access credentials.
        5.  **Conclusion in Manglish:** End with a concluding paragraph summarizing the key message in Manglish (e.g., "Ellavarum ee puthiya safety niyamangal sradhayode paalikkണം. Ningalude suraksha nammude adhya pradhanayam aanu.").
        """,
        "department": "Operations"
    },
    "hr_policy_update": {
        "prompt": """
        Generate a comprehensive HR policy memorandum regarding a new 'Work From Home (WFH) Policy' for eligible KMRL corporate office staff. The document should be detailed and approximately 500 words.
        - Memo To: All KMRL Corporate Staff
        - From: {name}, Head of Human Resources
        - Date: {date}
        - Subject: Introduction of the New Hybrid Work From Home (WFH) Policy
        
        The memo must include these sections:
        1.  **Preamble:** A brief introduction explaining the shift towards flexible work models post-pandemic and the benefits for work-life balance and productivity.
        2.  **Eligibility Criteria:** Clearly define which roles are eligible (e.g., non-operational, corporate functions like HR, Finance, IT) and the requirement of having served a minimum of one year at KMRL.
        3.  **Policy Guidelines:** Provide a detailed breakdown of the policy.
            - WFH Schedule: Employees can opt for up to 2 WFH days per week.
            - Core Hours: All WFH employees must be available online between 10:00 AM and 4:00 PM IST.
            - Technology & Security: Mention that employees must use KMRL-issued laptops and connect via the official VPN. Data security protocols must be strictly followed.
        4.  **Application Process:** Explain the steps for applying for WFH. 'Employees must submit a formal request through the HRMS portal, which will be subject to approval from their department head.'
        5.  **Frequently Asked Questions (FAQ):** Create a short FAQ section with at least three questions and answers, like 'Q: Will allowances be affected? A: Travel allowance will be prorated based on days attended in office.'
        6.  **Effective Date:** State that the policy will come into effect from the first of next month.
        """,
        "department": "HR"
    },
    "incident_report": {
        "prompt": """
        Write a formal, detailed incident report concerning a 'Signal Passed at Danger (SPAD)' event. The report should be structured and around 450 words long.
        - Report ID: INC-{random_int}/{year}
        - Date of Incident: Yesterday, {date}
        - Location: CUSAT Station, Platform 2, Southbound line.
        - Train Number: {train_id}
        - Train Operator: {name}
        
        The report must contain the following sections:
        1.  **Executive Summary:** A brief one-paragraph overview of the incident and the immediate outcome. (e.g., A train overshot a red signal by 15 meters, automatic train protection systems engaged, no injuries or damage).
        2.  **Timeline of Events:** Provide a precise, timestamped log of events leading up to, during, and after the incident. (e.g., '14:32: Train {train_id} approaches CUSAT station. 14:33: Signal C-45 shows a red aspect. 14:33:15: Train passes signal C-45. 14:33:17: On-board ATP system triggers emergency brakes.').
        3.  **Initial Findings & Analysis:** Describe the initial investigation. Mention that the train operator has been temporarily reassigned pending investigation and that the train's data logger has been retrieved for analysis. Discuss potential contributing factors being considered (e.g., operator distraction, rainy conditions affecting visibility).
        4.  **Immediate Corrective Actions Taken:** Detail the actions taken right after the incident, such as isolating the track section, informing the Operations Control Centre (OCC), and inspecting the braking system.
        5.  **Recommendations:** Suggest next steps, such as 'A full formal inquiry is to be launched' and 'A safety stand-down meeting with all train operators to be held by {deadline_date}'.
        """,
        "department": "Engineering"
    },
    "board_meeting_minutes": {
        "prompt": """
        Generate the official Minutes of a fictional KMRL Board of Directors Meeting. The document should be long, formal, and structured, around 600 words.
        - Meeting: 74th Board of Directors Meeting, Kochi Metro Rail Limited
        - Date: {date}
        - Time: 10:00 AM - 1:00 PM
        - Location: KMRL Board Room, Kochi
        
        - **Attendees**: List at least 5 names and their roles (e.g., {name}, Managing Director; {name}, Director of Finance; {name}, Govt. Nominee Director).
        - **Apologies**: Note one director who was unable to attend.
        
        The minutes must cover the following agenda items in separate, clearly marked sections:
        1.  **Item 74.1: Confirmation of Previous Minutes:** State that the minutes of the 73rd meeting were confirmed without amendment.
        2.  **Item 74.2: Review of Q2 Financial Performance:** Provide a paragraph summarizing the financial report presented by the Director of Finance. Include fictional figures for revenue, ridership, and operational costs. Mention a discussion point about rising energy costs.
        3.  **Item 74.3: Project Update on Phase II Extension:** Detail the progress on the new corridor. Mention land acquisition status (e.g., '95% complete') and procurement status for new rolling stock. Note a board directive to expedite the tender process.
        4.  **Item 74.4: Proposal for Unified Ticketing System with Water Metro:** Document the discussion on integrating ticketing systems. Note the board's approval 'in principle' and the formation of a sub-committee to study the technical feasibility.
        5.  **Item 74.5: Any Other Business (AOB):** Briefly mention a discussion on improving last-mile connectivity from stations.
        6.  **Resolutions & Action Items:** Create a summary markdown table with columns (Resolution No., Action Item, Responsible Person, Deadline). Include at least two action items from the meeting.
        - **Conclusion:** State the time the meeting concluded and the date of the next scheduled meeting.
        """,
        "department": "Executive"
    },
    "environmental_impact_note": {
        "prompt": """
        Write a detailed internal note summarizing a fictional Environmental Impact Assessment for a proposed solar panel installation project at the Muttom Depot. The note should be about 400 words.
        - To: Director of Projects
        - From: {name}, Manager (Environment)
        - Date: {date}
        - Subject: Preliminary Environmental Impact Note: 5MW Solar Power Project at Muttom Depot
        
        The note must be structured with the following headings:
        1.  **Project Background:** Describe the project's goal: to install a 5MW ground-mounted solar farm within the non-operational area of the Muttom Depot to reduce reliance on the state grid and lower the carbon footprint.
        2.  **Scope of Assessment:** Mention the key areas studied, including impact on local drainage patterns, flora/fauna, and potential for glare affecting train operators.
        3.  **Key Findings:** Summarize the assessment's conclusions.
            - **Positive Impacts:** Significant reduction in carbon emissions (estimate a fictional number of tons per year), and long-term operational cost savings.
            - **Negative Impacts:** Minimal negative impacts identified. Mention a potential for temporary disruption to local ground water drainage during construction of panel foundations.
        4.  **Proposed Mitigation Measures:** Detail the specific actions to be taken to counter the negative impacts. For example, 'Construction will not occur during the peak monsoon months (June-August),' and 'A new system of peripheral French drains will be constructed to ensure zero impact on depot drainage.'
        5.  **Conclusion & Recommendation:** Conclude that the project has a net positive environmental impact and recommend that the project proceed to the next stage of regulatory approval.
        """,
        "department": "Projects"
    }
}


def create_docx(text, file_path):
    """Creates and saves a .docx file with the given text."""
    doc = Document()
    heading = os.path.basename(file_path).split('.')[0].replace('_', ' ').title()
    doc.add_heading(heading, 0)
    doc.add_paragraph(text)
    doc.save(file_path)
    print(f"Generated DOCX document: {file_path}")

def create_pdf(text, file_path):
    """Creates and saves a .pdf file with the given text."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    heading = os.path.basename(file_path).split('.')[0].replace('_', ' ').title()
    pdf.cell(0, 10, txt=heading, ln=True, align='C')
    pdf.ln(10) 
    encoded_text = text.encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 10, txt=encoded_text)
    pdf.output(file_path)
    print(f"Generated PDF document: {file_path}")

def generate_fake_document(doc_type):
    """Generates a fake document of a specified type."""
    if doc_type not in DOCUMENT_TEMPLATES:
        return "Error: Document type not found."

    template = DOCUMENT_TEMPLATES[doc_type]["prompt"]
    department = DOCUMENT_TEMPLATES[doc_type]["department"]

    faker_data = {
        "company": fake.company(),
        "address": fake.address().replace('\n', ', '),
        "phone_number": fake.phone_number(),
        "invoice_id": fake.random_int(min=10000, max=99999),
        "po_id": fake.random_int(min=1000, max=9999),
        "random_int": fake.random_int(min=100, max=999),
        "year": "2025",
        "date": fake.date_this_year().strftime("%d-%b-%Y"),
        "due_date": fake.future_date(end_date="+30d").strftime("%d-%b-%Y"),
        "deadline_date": fake.future_date(end_date="+14d").strftime("%d-%b-%Y"),
        "name": fake.name(),
        "train_id": f"TRN-{random.randint(100, 199)}"
    }

    # Format the final prompt
    final_prompt = template.format(**faker_data)

    # Call Gemini API
    try:
        response = model.generate_content(final_prompt)
        return response.text, department
    except Exception as e:
        return f"Error generating content: {e}", None


if __name__ == "__main__":
    NUM_DOCUMENTS_TO_GENERATE = 15 
    OUTPUT_DIR = "generated_detailed_documents"
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for i in range(NUM_DOCUMENTS_TO_GENERATE):
        doc_content_type = random.choice(list(DOCUMENT_TEMPLATES.keys()))

        print(f"\n--- Generating document {i+1}/{NUM_DOCUMENTS_TO_GENERATE} (Type: {doc_content_type}) ---")
        content, dept = generate_fake_document(doc_content_type)

        if content:
            file_format = random.choice(['txt', 'pdf', 'docx'])
            
            file_name = f"{dept}_{doc_content_type}_{i+1}.{file_format}"
            file_path = os.path.join(OUTPUT_DIR, file_name)

            if file_format == 'txt':
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(content)
                print(f"Generated TXT document: {file_path}")
            elif file_format == 'docx':
                create_docx(content, file_path)
            elif file_format == 'pdf':
                create_pdf(content, file_path)