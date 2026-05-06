/**
 * Simple test for date formatting utilities.
 * Run this in browser console to verify timezone conversion works.
 */

import { formatLocalDateTime, formatLocalDate, formatLocalTime } from './dateFormat.js'

// Test data - UTC timestamps from API
const testDates = [
    "2024-01-15T14:30:00",      // 2:30 PM UTC
    "2024-01-15T19:40:00",      // 7:40 PM UTC  
    "2024-12-25T12:00:00",      // Noon UTC on Christmas
    "2024-06-15T06:15:00"       // 6:15 AM UTC
]

console.log("🕐 Testing Date Formatting Utilities")
console.log("=" * 50)

testDates.forEach((utcDate, index) => {
    console.log(`\nTest ${index + 1}: ${utcDate}`)
    console.log(`  Full DateTime: ${formatLocalDateTime(utcDate)}`)
    console.log(`  Date Only:     ${formatLocalDate(utcDate)}`)
    console.log(`  Time Only:     ${formatLocalTime(utcDate)}`)

    // Compare with old method (without 'Z')
    const oldMethod = new Date(utcDate).toLocaleString()
    const newMethod = formatLocalDateTime(utcDate)

    console.log(`  Old Method:    ${oldMethod}`)
    console.log(`  New Method:    ${newMethod}`)
    console.log(`  Match:         ${oldMethod === newMethod ? '❌ SAME (BAD)' : '✅ DIFFERENT (GOOD)'}`)
})

console.log("\n📋 Expected Results:")
console.log("- New method should show times in your local timezone")
console.log("- Old method might show incorrect times (depends on browser)")
console.log("- Times should be different if you're not in UTC timezone")

// Test edge cases
console.log("\n🧪 Edge Case Tests:")
console.log(`Null/undefined: ${formatLocalDateTime(null)}`)
console.log(`Empty string:   ${formatLocalDateTime('')}`)
console.log(`Already has Z:  ${formatLocalDateTime('2024-01-15T14:30:00Z')}`)

export { testDates }