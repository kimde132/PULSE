<template>
  <section
    :class="[
      'rounded-2xl bg-white/80 backdrop-blur border border-white',
      'shadow-[0_10px_30px_rgba(15,23,42,0.08)]',
      className,
    ]"
  >
    <slot />
  </section>
</template>

<script setup>
defineProps({ className: { type: String, default: "" } });
</script>