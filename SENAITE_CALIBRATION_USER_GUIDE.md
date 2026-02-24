# Motabiq 360: Senaite Calibration Module User Guide

Welcome to the Motabiq 360 Calibration add-on for Senaite. This module provides a complete ISO/IEC 17025:2017 compliant calibration system directly within your LIMS.

## Table of Contents
1. [Initial Setup](#initial-setup)
2. [Managing Measurement Standards](#managing-measurement-standards)
3. [Managing Client Instruments](#managing-client-instruments)
4. [Calibration Orders & Results](#calibration-orders--results)
5. [CSV Batch Import](#csv-batch-import)
6. [Issuing Certificates](#issuing-certificates)
7. [Dashboard & Monitoring](#dashboard--monitoring)

---

## Initial Setup
After installing the module, the system administrator should verify the initial calibration settings.

1. Navigate to **Site Setup** (Admin menu) -> **Calibration Settings** (in the Add-on Configuration section).
2. Set the **Lab Mode** to `Both` or `Calibration` to make the Calibration tab visible in the main navigation.
3. Update the **Lab Name**, **Accreditation Body** (e.g., ILAC), and **Accreditation Number**.
4. Enable **Send Email Notifications** and input the Lab Manager's Email to receive automated digests.

---

## Managing Measurement Standards
Measurement Standards are the laboratory's reference equipment used to calibrate other instruments. Accurate data here is critical for the Type B uncertainty calculations.

1. Go to **Calibration** -> **Measurement Standards**.
2. Click **Add Measurement Standard**.
3. Fill in the specific details:
   - **Certificate Number**: The traceability certificate number of the standard.
   - **Expanded Uncertainty (U)**: The uncertainty value from the standard's certificate.
   - **Coverage Factor (k)**: Typically 2 (representing approx 95% confidence).
   - **Next Calibration Due**: When the standard needs to be recalibrated. (The system will display a red badge if this date is past).

---

## Managing Client Instruments
Client Instruments are the assets sent by customers for calibration.

1. Go to **Calibration** -> **Client Instruments**.
2. Click **Add Client Instrument**.
3. Record the instrument specifics:
   - **Client**: Select the client who owns the instrument from your Senaite client list.
   - **Make**, **Model**, and **Serial Number**.
   - **Client Asset ID**: The internal tag number the client uses for this instrument.
   - **Tolerance / Max Permissible Error**: Example: `0.5 °C` or `0.1 g`. This is used to determine Pass/Fail status during calibration.
   - **Calibration Frequency (Months)**: Used to automatically calculate the Next Due Date upon issuing a certificate.

---

## Calibration Orders & Results
A Calibration Order groups all the measurements taken for a specific instrument during a single calibration event.

1. Go to **Calibration** -> **Orders** -> **Add Calibration Order**.
2. Select the **Client Instrument** being calibrated.
3. Specify the **Calibration Method** and the **Measurement Standard** used.
4. Record the **Environmental Conditions** (temperature, humidity, pressure) at the start and end of the calibration.

### Adding Results (Manual Entry)
Within a Calibration Order, you can add individual measurement points (Calibration Results):

1. Click **Add Calibration Result**.
2. Enter the **Nominal Value** (the target test point).
3. Record the **Reference Reading** (what the standard displayed).
4. Record the **UUT Reading** (what the instrument displayed).
5. If taking multiple readings, list them in **Repeated Readings** separated by semicolons (e.g., `10.1; 10.2; 10.1; 10.3`). The system automatically averages these and calculates the **Type A Uncertainty**.
6. Enter the **Reference Uncertainty** to calculate the **Type B Uncertainty**.
7. **Save**. The system will automatically run the uncertainty engine (Type A, Type B, Combined Uncertainty, Expanded Uncertainty, and En Number) and determine the **Pass/Fail** status based on the instrument's tolerance.

---

## CSV Batch Import
To save time during high-volume calibrations, you can import results via CSV.

1. On a Calibration Order, click the **Import Results (CSV)** action button.
2. Click **Download blank template** to get a pre-formatted CSV file with example data.
3. Fill in your data rows (Nominal Value, Reference Reading, UUT Reading, Repeated Readings, Reference Uncertainty).
4. **Upload** the file. The system will present a live preview table with all the calculated uncertainties and Pass/Fail statuses before committing.
5. Review the preview. If correct, click **Confirm Import** to generate all the result records at once.

---

## Issuing Certificates
The Calibration Order uses a specific workflow: `Draft` -> `In Progress` -> `Under Review` -> `Approved` -> `Issue Certificate`.

1. Once all results are entered and signed off, transition the Order to **Issue Certificate**.
2. **Automated Actions**:
   - A final **Calibration Certificate** is automatically generated.
   - The associated **Client Instrument's** `Next Due Date` is updated automatically based on its frequency.
   - If email notifications are enabled, the client receives an email alerting them that the certificate is ready.
3. To view or print the PDF Certificate, open the generated Calibration Certificate and click **Print Certificate**. (This relies on the `senaite.impress` module).

---

## Dashboard & Monitoring

The central **Calibration Workspace** provides an overview of laboratory health:

- **Open Orders**: Shows orders currently in `draft` or `in-progress` states.
- **Instruments Due Soon**: Highlights Client Instruments that need calibration within the next 30 days.
- **Overdue Standards**: A critical alert section showing Reference Standards whose calibration has expired, warning the lab manager to halt their use.
- **Recent Certificates**: Quick access to the most recently issued reports.
