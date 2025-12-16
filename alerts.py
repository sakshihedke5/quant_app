def check_alert(z, threshold):
    if z > threshold:
        return f"⚠️ Z-Score breached: {z:.2f}"
    return None
