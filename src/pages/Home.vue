<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'

type Transaction = {
  id: number
  desc: string
  amount: number
  type: 'income' | 'expense'
  date: string
}

const STORAGE_KEY = 'finance-tracker-transactions'
const DEFAULT_BUDGET = 1000

const transactions = ref<Transaction[]>([])
const filterType = ref<'all' | 'income' | 'expense'>('all')
const budgetLimit = ref(DEFAULT_BUDGET)
const newDesc = ref('')
const newAmount = ref<number | null>(null)
const newType = ref<'income' | 'expense'>('income')
const notificationLog = ref<string[]>([])
const formError = ref('')

const loadTransactions = () => {
  const stored = localStorage.getItem(STORAGE_KEY)

  if (stored) {
    try {
      const parsed = JSON.parse(stored) as Transaction[]
      transactions.value = parsed.map((tx) => ({ ...tx, date: tx.date || new Date().toISOString() }))
      return
    } catch {
      transactions.value = []
    }
  }

  transactions.value = [
    { id: 1, desc: 'Freelance work', amount: 850, type: 'income', date: new Date().toISOString() },
    { id: 2, desc: 'Groceries', amount: 125, type: 'expense', date: new Date().toISOString() },
    { id: 3, desc: 'Coffee shop', amount: 18, type: 'expense', date: new Date().toISOString() },
  ]
}

const saveTransactions = () => {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(transactions.value))
}

const nextId = () => Date.now() + Math.floor(Math.random() * 1000)

const filteredTransactions = computed(() => {
  if (filterType.value === 'all') return transactions.value
  return transactions.value.filter((tx) => tx.type === filterType.value)
})

const totalIncome = computed(() =>
  transactions.value.reduce((sum, tx) => (tx.type === 'income' ? sum + tx.amount : sum), 0),
)

const totalExpenses = computed(() =>
  transactions.value.reduce((sum, tx) => (tx.type === 'expense' ? sum + tx.amount : sum), 0),
)

const balance = computed(() => totalIncome.value - totalExpenses.value)

const isOverBudget = computed(() => totalExpenses.value > budgetLimit.value)

const expensePercentage = computed(() => {
  if (!budgetLimit.value) return 0
  return Math.min(100, Math.round((totalExpenses.value / budgetLimit.value) * 100))
})

const budgetStatus = computed(() => {
  if (transactions.value.length === 0) return 'No transactions yet'
  if (isOverBudget.value) return 'Over budget'
  return 'Within budget'
})

const categorySummary = computed(() => {
  const totals = transactions.value.reduce(
    (acc, tx) => {
      acc[tx.type] += tx.amount
      return acc
    },
    { income: 0, expense: 0 },
  )

  return [
    { label: 'Income', amount: totals.income },
    { label: 'Expenses', amount: totals.expense },
  ]
})

const formatCurrency = (value: number) =>
  new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value)

const formatDate = (dateString: string) =>
  new Date(dateString).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })

const addTransaction = () => {
  formError.value = ''

  if (!newDesc.value.trim()) {
    formError.value = 'Description is required.'
    return
  }

  if (!newAmount.value || newAmount.value <= 0) {
    formError.value = 'Amount must be greater than zero.'
    return
  }

  transactions.value.unshift({
    id: nextId(),
    desc: newDesc.value.trim(),
    amount: Number(newAmount.value),
    type: newType.value,
    date: new Date().toISOString(),
  })

  newDesc.value = ''
  newAmount.value = null
  newType.value = 'income'
}

const deleteTransaction = (id: number) => {
  transactions.value = transactions.value.filter((tx) => tx.id !== id)
}

const clearAll = () => {
  transactions.value = []
}

watch(transactions, saveTransactions, { deep: true })

watch(balance, (current) => {
  if (current < 0) {
    notificationLog.value.unshift(`Negative balance alert: ${formatCurrency(current)}.`)
  }
})

watch(isOverBudget, (current, previous) => {
  if (current && !previous) {
    notificationLog.value.unshift('Budget exceeded — review your expenses.')
  }

  if (!current && previous) {
    notificationLog.value.unshift('Budget is back within limit.')
  }
})

onMounted(loadTransactions)
</script>

<template>
  <main class="min-h-screen bg-slate-50 text-slate-900">
    <div class="mx-auto w-full max-w-screen-2xl px-4 py-8 sm:px-6 lg:px-8">
      <div class="grid gap-6 xl:grid-cols-[1.4fr_1fr]">
        <section class="w-full rounded-[2rem] bg-white p-6 shadow-[0_18px_50px_rgba(15,23,42,0.08)] ring-1 ring-slate-200">
          <p class="text-sm font-semibold uppercase tracking-[0.22em] text-emerald-600">Personal Finance Tracker</p>
          <h1 class="mt-4 text-3xl font-semibold leading-tight text-slate-900 sm:text-4xl">Track income, expenses, and budget health.</h1>
          <p class="mt-3 max-w-2xl text-slate-600">This demo uses computed properties, methods, and watchers to keep your data reactive and saved locally.</p>

          <div class="mt-8 rounded-[1.75rem] bg-slate-900 p-6 text-white shadow-lg">
            <div class="space-y-4">
              <div class="flex items-center justify-between">
                <span class="text-sm text-slate-300">Balance</span>
                <span :class="['text-lg font-semibold', balance < 0 ? 'text-rose-400' : 'text-emerald-300']">{{ formatCurrency(balance) }}</span>
              </div>
              <div class="flex items-center justify-between">
                <span class="text-sm text-slate-300">Budget limit</span>
                <span class="text-sm font-medium text-slate-200">{{ formatCurrency(budgetLimit) }}</span>
              </div>
              <div class="flex items-center justify-between">
                <span class="text-sm text-slate-300">Expense ratio</span>
                <span class="text-sm font-medium text-slate-200">{{ expensePercentage }}%</span>
              </div>
              <div class="overflow-hidden rounded-full bg-slate-800/70 h-3">
                <div class="h-full rounded-full bg-gradient-to-r from-emerald-400 to-cyan-400" :style="{ width: expensePercentage + '%' }"></div>
              </div>
              <div class="flex items-center justify-between pt-1">
                <span class="text-sm text-slate-300">Status</span>
                <span :class="['text-sm font-semibold', isOverBudget ? 'text-rose-300' : 'text-emerald-300']">{{ budgetStatus }}</span>
              </div>
            </div>
          </div>
        </section>

        <section class="rounded-[2rem] bg-white p-6 shadow-[0_18px_50px_rgba(15,23,42,0.08)] ring-1 ring-slate-200">
          <div class="grid gap-6 lg:grid-cols-2">
            <div class="space-y-4">
              <div>
                <h2 class="text-xl font-semibold text-slate-900">Add transaction</h2>
                <p class="mt-2 text-sm text-slate-500">Add income or expense items to update your summary.</p>
              </div>

              <form @submit.prevent="addTransaction" class="space-y-4">
                <label class="block text-sm font-medium text-slate-700">
                  Description
                  <input class="mt-2 w-full rounded-2xl border border-slate-300 bg-slate-50 px-4 py-3 text-slate-900 outline-none transition focus:border-emerald-400 focus:ring-2 focus:ring-emerald-200" v-model="newDesc" placeholder="e.g. Salary, Rent" />
                </label>

                <label class="block text-sm font-medium text-slate-700">
                  Amount
                  <input class="mt-2 w-full rounded-2xl border border-slate-300 bg-slate-50 px-4 py-3 text-slate-900 outline-none transition focus:border-emerald-400 focus:ring-2 focus:ring-emerald-200" v-model.number="newAmount" type="number" min="0.01" step="0.01" placeholder="0.00" />
                </label>

                <label class="block text-sm font-medium text-slate-700">
                  Type
                  <select class="mt-2 w-full rounded-2xl border border-slate-300 bg-slate-50 px-4 py-3 text-slate-900 outline-none transition focus:border-emerald-400 focus:ring-2 focus:ring-emerald-200" v-model="newType">
                    <option value="income">Income</option>
                    <option value="expense">Expense</option>
                  </select>
                </label>

                <div class="flex flex-col gap-3 sm:flex-row sm:items-center">
                  <button class="inline-flex items-center justify-center rounded-2xl bg-emerald-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-emerald-500" type="submit">Add transaction</button>
                  <button class="inline-flex items-center justify-center rounded-2xl bg-slate-100 px-5 py-3 text-sm font-semibold text-slate-700 transition hover:bg-slate-200" type="button" @click="clearAll">Clear all</button>
                </div>

                <p v-if="formError" class="text-sm font-medium text-rose-600">{{ formError }}</p>
              </form>
            </div>

            <div class="space-y-4">
              <div>
                <h2 class="text-xl font-semibold text-slate-900">Overview</h2>
                <p class="mt-2 text-sm text-slate-500">Filter and review your budget summary.</p>
              </div>

              <div class="rounded-3xl bg-slate-50 p-4">
                <div class="space-y-3">
                  <div v-for="item in categorySummary" :key="item.label" class="flex items-center justify-between rounded-2xl bg-white px-4 py-3 shadow-sm ring-1 ring-slate-200">
                    <span class="text-sm text-slate-600">{{ item.label }}</span>
                    <strong class="text-sm font-semibold text-slate-900">{{ formatCurrency(item.amount) }}</strong>
                  </div>
                </div>
              </div>

              <div class="space-y-3">
                <div class="flex flex-wrap gap-3">
                  <button type="button" @click="filterType = 'all'" :class="filterType === 'all' ? 'rounded-full bg-emerald-600 px-4 py-2 text-sm font-semibold text-white shadow-sm' : 'rounded-full border border-slate-300 bg-white px-4 py-2 text-sm text-slate-700 transition hover:bg-slate-50'">All</button>
                  <button type="button" @click="filterType = 'income'" :class="filterType === 'income' ? 'rounded-full bg-emerald-600 px-4 py-2 text-sm font-semibold text-white shadow-sm' : 'rounded-full border border-slate-300 bg-white px-4 py-2 text-sm text-slate-700 transition hover:bg-slate-50'">Income</button>
                  <button type="button" @click="filterType = 'expense'" :class="filterType === 'expense' ? 'rounded-full bg-emerald-600 px-4 py-2 text-sm font-semibold text-white shadow-sm' : 'rounded-full border border-slate-300 bg-white px-4 py-2 text-sm text-slate-700 transition hover:bg-slate-50'">Expense</button>
                </div>

                <label class="block text-sm font-medium text-slate-700">
                  Budget limit
                  <input class="mt-2 w-full rounded-2xl border border-slate-300 bg-slate-50 px-4 py-3 text-slate-900 outline-none transition focus:border-emerald-400 focus:ring-2 focus:ring-emerald-200" v-model.number="budgetLimit" type="number" min="0" />
                </label>
              </div>
            </div>
          </div>
        </section>
      </div>

      <div class="mt-6 grid gap-6 xl:grid-cols-[1.8fr_1fr]">
        <section class="rounded-[2rem] bg-white p-6 shadow-[0_18px_50px_rgba(15,23,42,0.08)] ring-1 ring-slate-200">
          <div class="flex items-center justify-between gap-4 pb-4">
            <div>
              <h2 class="text-xl font-semibold text-slate-900">Transactions</h2>
              <p class="text-sm text-slate-500">{{ filteredTransactions.length }} item(s) shown</p>
            </div>
          </div>

          <div class="overflow-hidden rounded-[1.5rem] border border-slate-200">
            <table class="min-w-full divide-y divide-slate-200">
              <thead class="bg-slate-50">
                <tr>
                  <th class="px-4 py-3 text-left text-xs font-semibold uppercase tracking-[0.18em] text-slate-500">Description</th>
                  <th class="px-4 py-3 text-left text-xs font-semibold uppercase tracking-[0.18em] text-slate-500">Amount</th>
                  <th class="px-4 py-3 text-left text-xs font-semibold uppercase tracking-[0.18em] text-slate-500">Type</th>
                  <th class="px-4 py-3 text-left text-xs font-semibold uppercase tracking-[0.18em] text-slate-500">Date</th>
                  <th class="px-4 py-3"></th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200 bg-white">
                <tr v-for="tx in filteredTransactions" :key="tx.id" class="transition hover:bg-slate-50">
                  <td class="px-4 py-4 text-sm text-slate-700">{{ tx.desc }}</td>
                  <td class="px-4 py-4 text-sm font-semibold" :class="tx.type === 'income' ? 'text-emerald-600' : 'text-rose-600'">{{ formatCurrency(tx.amount) }}</td>
                  <td class="px-4 py-4 text-sm text-slate-700 capitalize">{{ tx.type }}</td>
                  <td class="px-4 py-4 text-sm text-slate-500">{{ formatDate(tx.date) }}</td>
                  <td class="px-4 py-4 text-right">
                    <button class="rounded-full bg-rose-500 px-3 py-2 text-xs font-semibold text-white transition hover:bg-rose-400" @click="deleteTransaction(tx.id)">Delete</button>
                  </td>
                </tr>
                <tr v-if="filteredTransactions.length === 0">
                  <td colspan="5" class="px-4 py-8 text-center text-sm text-slate-500">No transactions available.</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section class="rounded-[2rem] bg-white p-6 shadow-[0_18px_50px_rgba(15,23,42,0.08)] ring-1 ring-slate-200">
          <h2 class="text-xl font-semibold text-slate-900">Notifications</h2>
          <p class="mt-2 text-sm text-slate-500">Alerts from watchers and budget changes.</p>
          <div class="mt-5 space-y-3">
            <div v-if="notificationLog.length === 0" class="rounded-3xl bg-slate-50 px-4 py-4 text-sm text-slate-600">No alerts yet.</div>
            <div v-else class="space-y-3">
              <div v-for="(note, index) in notificationLog" :key="index" class="rounded-3xl bg-slate-50 px-4 py-4 text-sm text-slate-700">{{ note }}</div>
            </div>
          </div>
        </section>
      </div>
    </div>
  </main>
</template>
