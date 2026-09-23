// toBeInTheDocument ve s. matcher-leri burdan gelir
import '@testing-library/jest-dom/vitest'

import { afterEach } from 'vitest'
import { cleanup } from '@testing-library/react'

// globals: false oldugu ucun RTL ozu temizlemir, elle yazmaq lazimdir
afterEach(() => {
  cleanup()
})
