"use client"

import { useState, useCallback } from 'react'
import { useRouter } from 'next/navigation'
import { Upload, FileText, Loader2 } from 'lucide-react'
import { toast } from 'sonner'
import { api } from '@/lib/api'

export default function PGNUploader() {
  const router = useRouter()
  const [isDragging, setIsDragging] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const [pgnText, setPgnText] = useState('')
  const [playerName, setPlayerName] = useState('')

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
  }, [])

  const handleDrop = useCallback(async (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)

    const files = Array.from(e.dataTransfer.files)
    const pgnFile = files.find(f => f.name.endsWith('.pgn'))

    if (!pgnFile) {
      toast.error('Please upload a .pgn file')
      return
    }

    await uploadFile(pgnFile)
  }, [])

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    if (!file.name.endsWith('.pgn')) {
      toast.error('Please upload a .pgn file')
      return
    }

    await uploadFile(file)
  }

  const uploadFile = async (file: File) => {
    setIsUploading(true)
    try {
      const result = await api.analyzeGameFile(file, playerName || undefined)
      toast.success('Game analyzed successfully!')
      router.push(`/dashboard?session=${result.session_id}`)
    } catch (error) {
      console.error('Upload error:', error)
      // Error toast is handled by API interceptor
    } finally {
      setIsUploading(false)
    }
  }

  const handlePgnSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!pgnText.trim()) {
      toast.error('Please enter PGN text')
      return
    }

    setIsUploading(true)
    try {
      const result = await api.analyzeGame(pgnText, playerName || undefined)
      toast.success('Game analyzed successfully!')
      router.push(`/dashboard?session=${result.session_id}`)
    } catch (error) {
      console.error('Analysis error:', error)
      // Error toast is handled by API interceptor
    } finally {
      setIsUploading(false)
    }
  }

  return (
    <div className="w-full max-w-4xl mx-auto space-y-8">
      {/* Player Name Input */}
      <div className="space-y-2">
        <label htmlFor="playerName" className="block text-sm font-medium text-gray-700">
          Player Name (Optional)
        </label>
        <input
          id="playerName"
          type="text"
          value={playerName}
          onChange={(e) => setPlayerName(e.target.value)}
          placeholder="Enter your name"
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          disabled={isUploading}
        />
      </div>

      {/* File Upload Area */}
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`
          relative border-2 border-dashed rounded-lg p-12 text-center transition-colors
          ${isDragging ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-gray-400'}
          ${isUploading ? 'opacity-50 pointer-events-none' : ''}
        `}
      >
        <input
          type="file"
          accept=".pgn"
          onChange={handleFileSelect}
          className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
          disabled={isUploading}
        />
        
        <div className="space-y-4">
          {isUploading ? (
            <>
              <Loader2 className="w-12 h-12 mx-auto text-blue-500 animate-spin" />
              <p className="text-lg font-medium text-gray-700">Analyzing game...</p>
              <p className="text-sm text-gray-500">This may take a minute</p>
            </>
          ) : (
            <>
              <Upload className="w-12 h-12 mx-auto text-gray-400" />
              <div>
                <p className="text-lg font-medium text-gray-700">
                  Drop your PGN file here
                </p>
                <p className="text-sm text-gray-500 mt-1">
                  or click to browse
                </p>
              </div>
              <p className="text-xs text-gray-400">
                Supports .pgn files from Chess.com, Lichess, and other platforms
              </p>
            </>
          )}
        </div>
      </div>

      {/* Divider */}
      <div className="relative">
        <div className="absolute inset-0 flex items-center">
          <div className="w-full border-t border-gray-300"></div>
        </div>
        <div className="relative flex justify-center text-sm">
          <span className="px-2 bg-white text-gray-500">Or paste PGN text</span>
        </div>
      </div>

      {/* PGN Text Input */}
      <form onSubmit={handlePgnSubmit} className="space-y-4">
        <div className="space-y-2">
          <label htmlFor="pgnText" className="block text-sm font-medium text-gray-700">
            PGN Text
          </label>
          <textarea
            id="pgnText"
            value={pgnText}
            onChange={(e) => setPgnText(e.target.value)}
            placeholder="Paste your PGN here..."
            rows={10}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent font-mono text-sm"
            disabled={isUploading}
          />
        </div>

        <button
          type="submit"
          disabled={isUploading || !pgnText.trim()}
          className="w-full px-6 py-3 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
        >
          {isUploading ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              Analyzing...
            </>
          ) : (
            <>
              <FileText className="w-5 h-5" />
              Analyze Game
            </>
          )}
        </button>
      </form>
    </div>
  )
}

// Made with Bob