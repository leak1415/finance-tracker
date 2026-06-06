<template>
  <div>
    <header class="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-slate-200">
      <div class="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-3 sm:px-6 lg:px-8">
        <div class="flex items-center gap-4">
          <a href="/" class="text-lg font-bold text-slate-900">Finance</a>
        </div>
        <nav class="flex items-center gap-3">
          <router-link to="/" class="text-sm text-slate-700 hover:text-slate-900">Home</router-link>
        </nav>
      </div>
    </header>

    <slot />

    <footer class="mt-12 border-t border-slate-200 bg-white/60">
      <div class="mx-auto max-w-7xl px-4 py-6 text-center text-sm text-slate-500 sm:px-6 lg:px-8">© Your Name — Finance Tracker</div>
    </footer>
  </div>
</template>
