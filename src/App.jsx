import { useState } from 'react'
import './App.css'

function App() {

  const [data, setData] = useState([])
  const [message, setMessage] = useState(null)
  const [loading, setLoading] = useState(false)
  
  const MAX_FILE_SIZE = 10 * 1024 * 1024 // 10 MB

  const handleFileChange = async (event) => {
    const file = event.target.files && event.target.files[0];
    if (!file) return;

    // Reset value input agar user bisa upload file yang sama berkali-kali jika mau
    event.target.value = '';

    //reset state
    setMessage(null);

    //1. size validate
    if (file.size > MAX_FILE_SIZE) {
      const msg = `File size exceeds the maximum limit of ${(file.size / 1024 / 1024).toFixed(2)}MB. Max 10MB allowed.`;
      setMessage({ type: 'error', text: msg });
      console.error(msg);
      return;
    }
    //2. read file content
    const allowedExtensions = ['csv', 'xml', 'xlsx', 'pdf'];
    const fileExtension = file.name.split('.').pop().toLowerCase();
    if (!allowedExtensions.includes(fileExtension)) {
      const msg = `File extension not allowed: .${fileExtension}. Please upload a valid file with format: CSV, XML, XLSX, PDF.`;
      setMessage({ type: 'error', text: msg });
      console.error(msg);
      return;
    }

    //upload
    await uploadFile(file);
  };

  const uploadFile = async (file) => {
    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      //send to backend python fastapi
      const response = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        //error from backend
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `Upload failed with status: ${response.status}`);
      }

      const result = await response.json();

      //mapping
      if (Array.isArray(result.data)) {
        // Append data baru ke data yang sudah ada
        setData(prevData => [...prevData, ...result.data]);
        setMessage({ type: 'success', text: `File uploaded and processed successfully: ${file.name}` });
        console.log('Upload success:', result.data);
      } else {
        throw new Error('Invalid format received from server.');
      }
    } catch (error) {
      const errorMsg = error.message || 'An unknown error occurred during file upload.';
      setMessage({ type: 'error', text: errorMsg });
      console.error('Upload Error:', errorMsg); // output to browser terminal
    } finally {
      setLoading(false);
    }
  };

  // Mendapatkan semua header unik dari data yang ada (untuk kolom dinamis)
  // const getHeaders = () => {
  //   const headers = new Set();
  //   data.forEach(row => Object.keys(row).forEach(k => headers.add(k)));
  //   return Array.from(headers);
  // };
  // const dynamicHeaders = getHeaders();

  return (
    <div className="App" style={{ padding: '20px' }}>
      <h1>Sistem Autofill Data Siswa</h1>
      
      <div className="card" style={{ marginBottom: '20px' }}>
        <div className="upload-container">
          <label htmlFor="file-upload" style={{ display: 'block', marginBottom: '10px', fontWeight: 'bold' }}>
            Upload File (CSV, XML, XLSX, PDF - Max 10MB)
          </label>
          <input 
            id="file-upload"
            type="file" 
            accept=".csv,.xml,.xlsx,.pdf"
            onChange={handleFileChange}
            disabled={loading}
          />
        </div>

        {loading && <p>Sedang memproses file...</p>}

        {/* Flash Message Area */}
        {message && (
          <div 
            style={{
              marginTop: '15px',
              padding: '10px',
              borderRadius: '4px',
              backgroundColor: message.type === 'error' ? '#ffebee' : '#e8f5e9',
              color: message.type === 'error' ? '#c62828' : '#2e7d32',
              border: `1px solid ${message.type === 'error' ? '#ef9a9a' : '#a5d6a7'}`
            }}
          >
            <strong>{message.type === 'error' ? 'Error: ' : 'Sukses: '}</strong>
            {message.text}
          </div>
        )}
      </div>
      {/* Tabel Autofill */}
      <div className="table-responsive" style={{ overflowX: 'auto' }}>
        <table border="1" cellPadding="8" style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
          <thead style={{ backgroundColor: '#f5f5f5' }}>
            <tr>
              <th>Student Name</th>
              <th>Email</th>
              <th>Phone</th>
              <th>Address</th>
              <th>Parent Name</th>
              <th>Parent Phone</th>
              <th>Grades</th>
              <th>Permitted</th>
              <th>Absent</th>
              <th>Sick</th>
              <th>Result</th>
              {/* Render Header Secara Dinamis
              {dynamicHeaders.length > 0 ? (
                dynamicHeaders.map((key) => (
                  <th key={key} style={{ textTransform: 'capitalize' }}>
                    {key.replace(/_/g, ' ')}
                  </th>
                ))
              ) : (
                <th>Data Table</th>
              )} */}
            </tr>
          </thead>
          <tbody>
            {data.length > 0 ? (
              data.map((row, index) => (
                <tr key={index}>
                  <td>{row.student_name}</td>
                  <td>{row.student_email}</td>
                  <td>{row.student_phone}</td>
                  <td>{row.student_address}</td>
                  <td>{row.parent_student_name}</td>
                  <td>{row.parent_phone}</td>
                  <td>{row.student_grades}</td>
                  <td>{row.total_student_permitted}</td>
                  <td>{row.total_student_absent}</td>
                  <td>{row.total_student_sick}</td>
                  <td>{row.student_result}</td>
                  {/* Render Cell Sesuai Header Dinamis
                  {dynamicHeaders.map((key) => (
                    <td key={key}>{row[key] || ''}</td>
                  ))} */}
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan="11" style={{ textAlign: 'center', padding: '20px', color: '#888' }}>
                  Silakan upload file untuk melihat data.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default App;
