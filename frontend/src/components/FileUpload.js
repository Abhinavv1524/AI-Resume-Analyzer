import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, File, CheckCircle } from 'lucide-react';

const FileUpload = ({ onFileSelect, file, setFile }) => {
  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      setFile(acceptedFiles[0]);
      onFileSelect(acceptedFiles[0]);
    }
  }, [onFileSelect, setFile]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx']
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024
  });

  return (
    <div {...getRootProps()} className={`dropzone ${isDragActive ? 'active' : ''}`}>
      <input {...getInputProps()} />
      {file ? (
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '1rem' }}>
          <div style={{
            width: '60px',
            height: '60px',
            background: 'rgba(16, 185, 129, 0.1)',
            borderRadius: '12px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: 'var(--secondary)'
          }}>
            <File size={28} />
          </div>
          <div style={{ textAlign: 'left' }}>
            <div style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{file.name}</div>
            <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
              {(file.size / 1024 / 1024).toFixed(2)} MB • Click to replace
            </div>
          </div>
          <CheckCircle size={24} color="var(--secondary)" style={{ marginLeft: 'auto' }} />
        </div>
      ) : (
        <>
          <div className="dropzone-icon">
            <Upload size={36} />
          </div>
          <p style={{ fontWeight: 600, fontSize: '1.125rem', marginBottom: '0.5rem' }}>
            Drag & drop your resume here
          </p>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
            or click to browse files
          </p>
          <p style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>
            Supports PDF and DOCX • Max 10MB
          </p>
        </>
      )}
    </div>
  );
};

export default FileUpload;
