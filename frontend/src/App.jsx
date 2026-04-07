import { useState } from "react";

export default function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleUpload = (e) => {
    setFile(e.target.files[0]);
  };

  const sendToBackend = async () => {
    if (!file) return alert("Upload image first");

    const formData = new FormData();
    formData.append("file", file);

    setLoading(true);

    try {
      const res = await fetch("http://127.0.0.1:5000/ocr", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();
      setResult(data);
    } catch (err) {
      console.error(err);
      alert("Error calling backend");
    }

    setLoading(false);
  };

  // 🔥 Handle cell edit safely
  const handleEdit = (day, index, value) => {
    const updated = JSON.parse(JSON.stringify(result));
    updated.data.timetable[day][index] = value;
    setResult(updated);
  };

  // 🔥 Save (currently logs)
  const handleSave = () => {
    console.log("Final Timetable:", result.data.timetable);
    alert("Saved! (Check console)");
  };

  return (
    <div style={{ padding: 20, fontFamily: "sans-serif" }}>
      <h1>📅 Timetable OCR</h1>

      {/* Upload */}
      <input type="file" onChange={handleUpload} />
      <br /><br />

      <button onClick={sendToBackend}>Extract Timetable</button>

      {loading && <p>Processing...</p>}

      {/* 🔥 BREAKS */}
      {result && result.breaks && result.breaks.length > 0 && (
        <div style={{ marginTop: 20 }}>
          <h3>⏸ Breaks & Events</h3>
          {result.breaks.map((b, i) => (
            <p key={i}>
              <b>{b.type}</b>: {b.time}
            </p>
          ))}
        </div>
      )}

      {/* 🔥 GRID TABLE */}
      {result && result.data && (
        <div style={{ marginTop: 20, overflowX: "auto" }}>
          <table border="1" cellPadding="10">
            <thead>
              <tr>
                <th>Day</th>
                {result.data.time_slots.map((time, i) => (
                  <th key={i}>{time}</th>
                ))}
              </tr>
            </thead>

            <tbody>
              {Object.entries(result.data.timetable).map(([day, subjects]) => (
                <tr key={day}>
                  <td><b>{day}</b></td>

                  {result.data.time_slots.map((_, i) => (
                    <td key={i}>
                      <input
                        value={subjects[i] || ""}
                        onChange={(e) =>
                          handleEdit(day, i, e.target.value)
                        }
                        style={{
                          width: "100px",
                          border: "none",
                          outline: "none",
                          textAlign: "center",
                        }}
                      />
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>

          {/* 🔥 SAVE BUTTON */}
          <button
            onClick={handleSave}
            style={{ marginTop: 15, padding: "8px 16px" }}
          >
            Save Timetable
          </button>
        </div>
      )}
    </div>
  );
}