"use client";

import React from 'react'
import { ConfigurationInitializer } from '../ConfigurationInitializer'
import ProtectedRoute from '@/components/ProtectedRoute'

const layout = ({ children }: { children: React.ReactNode }) => {
  return (
    <ProtectedRoute>
      <ConfigurationInitializer>
        {children}
      </ConfigurationInitializer>
    </ProtectedRoute>
  )
}

export default layout
