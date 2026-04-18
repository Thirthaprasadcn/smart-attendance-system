from fpdf import FPDF

class ProjectSynopsis(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 16)
        self.cell(0, 10, 'Project Synopsis: VisionTrack Pro', 0, 1, 'C')
        self.set_font('helvetica', 'I', 10)
        self.cell(0, 10, 'Professional Biometric Intelligence & Automated Alerting System', 0, 1, 'C')
        self.ln(10)

    def chapter_title(self, label):
        self.set_font('helvetica', 'B', 12)
        self.set_fill_color(240, 240, 240)
        self.cell(0, 8, label, 0, 1, 'L', fill=True)
        self.ln(4)

    def chapter_body(self, body):
        self.set_font('helvetica', '', 10)
        self.multi_cell(0, 6, body)
        self.ln()

def generate_pdf():
    pdf = ProjectSynopsis()
    pdf.add_page()

    # 1. Introduction
    pdf.chapter_title('1. Project Introduction')
    pdf.chapter_body(
        "VisionTrack Pro is an advanced, AI-driven facial recognition and automated alerting system designed "
        "for high-security environments and enterprise personnel management. The system utilizes cutting-edge "
        "Deep Learning models to identify individuals in real-time and provide instantaneous communication bridges "
        "to administrators via secure email channels."
    )

    # 2. Objectives
    pdf.chapter_title('2. Key Objectives')
    pdf.chapter_body(
        "- Real-time facial detection and identification using YOLOv8 and FaceNet.\n"
        "- Automated instant email notification upon successful personnel identification.\n"
        "- Direct-to-JSON biometric storage for privacy, portability, and high-speed data access.\n"
        "- Minimalist, professional HUD (Heads-Up Display) for monitoring stations.\n"
        "- Seamless self-service enrollment process for new and historical personnel."
    )

    # 3. Technology Stack
    pdf.chapter_title('3. Technology Stack')
    pdf.chapter_body(
        "- Frontend Framework: Streamlit (Advanced Dynamic UI)\n"
        "- Computer Vision: OpenCV, Ultralytics YOLOv8\n"
        "- Deep Learning: PyTorch, FaceNet (MTCNN + InceptionResnetV1)\n"
        "- Data Management: JSON Personnel Vault\n"
        "- Communication: SMTP (Simple Mail Transfer Protocol)\n"
        "- Language: Python 3.10+"
    )

    # 4. Core Modules
    pdf.chapter_title('4. Core Modules')
    pdf.chapter_body(
        "- Surveillance Watch: Real-time identification with dynamic HUD overlays.\n"
        "- Biometric Enrollment: Multi-sample data acquisition for high accuracy.\n"
        "- Presence Journal: Automated tracking of identified individuals with timestamping.\n"
        "- Direct Alert Bridge: Immediate SMTP-based transmission of security events.\n"
        "- Historical Archive: Pre-populated profiles for rapid system calibration."
    )

    # 5. Conclusion
    pdf.chapter_title('5. Conclusion')
    pdf.chapter_body(
        "VisionTrack Pro transforms traditional attendance and security monitoring into a proactive intelligence "
        "tool. By removing the dependency on heavy SQL databases and prioritizing zero-latency email alerts, "
        "it provides a modern, cloud-independent solution for personnel identification."
    )

    file_path = 'VisionTrack_Pro_Synopsis.pdf'
    pdf.output(file_path)
    print(f"Synopsis successfully generated: {file_path}")

if __name__ == '__main__':
    generate_pdf()
