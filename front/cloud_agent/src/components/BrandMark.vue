<template>
  <svg
    class="brand-mark"
    :width="size"
    :height="size"
    viewBox="0 0 48 48"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    aria-hidden="true"
  >
    <rect x="1" y="1" width="46" height="46" rx="14" fill="#176B4D" />
    <circle cx="38" cy="10" r="6" fill="#57B58A" fill-opacity="0.42" />
    <path
      d="M14.8 32H33c3.87 0 7-2.91 7-6.5 0-3.23-2.54-5.91-5.86-6.41C32.68 14.86 28.65 12 24 12c-5.28 0-9.68 3.69-10.56 8.55C10.31 21.14 8 23.73 8 26.75 8 29.65 10.81 32 14.8 32Z"
      fill="#F7FBF8"
    />
    <path
      d="M15.5 29.5C21.8 29.55 27.25 26.55 32.4 20.3"
      stroke="#176B4D"
      stroke-width="2.4"
      stroke-linecap="round"
    />
    <path
      d="M27.8 20.6L33.2 19.4L32.2 24.5"
      stroke="#176B4D"
      stroke-width="2.4"
      stroke-linecap="round"
      stroke-linejoin="round"
    />
    <path d="M13 36.5H26" stroke="#CBE7D7" stroke-width="2" stroke-linecap="round" />
  </svg>
</template>

<script setup lang="ts">
withDefaults(defineProps<{ size?: number }>(), {
  size: 38,
})
</script>

<style scoped>
.brand-mark {
  display: block;
  flex: 0 0 auto;
  filter: drop-shadow(0 5px 10px rgba(23, 107, 77, 0.18));
}
</style>
