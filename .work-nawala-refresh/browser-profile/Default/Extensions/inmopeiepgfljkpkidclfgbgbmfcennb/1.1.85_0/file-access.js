document.getElementById('open').addEventListener('click', () => {
  chrome.tabs.create({
    url: `chrome://extensions/?id=${chrome.runtime.id}`,
  })
})
