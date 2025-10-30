// 1. 照片上传弹窗控制
const photoModal = document.getElementById('photo-modal');
const addPhotoBtn = document.getElementById('add-photo-btn');
const closeModalBtn = document.getElementById('close-modal');
const photoForm = document.getElementById('photo-form');

addPhotoBtn.addEventListener('click', () => {
    photoModal.style.display = 'flex';
    photoForm.reset();
});

closeModalBtn.addEventListener('click', () => {
    photoModal.style.display = 'none';
});

photoModal.addEventListener('click', (e) => {
    if (e.target === photoModal) {
        photoModal.style.display = 'none';
    }
});

// 2. 上传照片功能
photoForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData(photoForm);
    
    try {
        const res = await fetch('/upload-photo', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        
        if (data.status === 'success') {
            alert('照片上传成功！');
            photoModal.style.display = 'none';
            window.location.reload();
        } else {
            alert('上传失败：' + data.msg);
        }
    } catch (err) {
        alert('网络错误，请重试');
        console.error(err);
    }
});

// 3. 发送悄悄话功能
const sendMessageBtn = document.getElementById('send-message-btn');
const messageInput = document.getElementById('message-input');

sendMessageBtn.addEventListener('click', async () => {
    const content = messageInput.value.trim();
    if (!content) {
        alert('请输入想说的话~');
        return;
    }
    
    try {
        const res = await fetch('/send-message', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: `content=${encodeURIComponent(content)}`
        });
        const data = await res.json();
        
        if (data.status === 'success') {
            messageInput.value = '';
            window.location.reload();
        } else {
            alert('发送失败：' + data.msg);
        }
    } catch (err) {
        alert('网络错误，请重试');
        console.error(err);
    }
});

// 4. 删除照片功能
document.querySelectorAll('.delete-photo-btn').forEach(btn => {
    btn.addEventListener('click', async () => {
        const confirmDelete = confirm('确定要删除这张照片吗？删除后无法恢复！');
        if (!confirmDelete) return;
        
        const photoId = btn.getAttribute('data-photo-id');
        try {
            const res = await fetch(`/delete-photo/${photoId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
            });
            const data = await res.json();
            
            if (data.status === 'success') {
                alert('照片删除成功！');
                window.location.reload();
            } else {
                alert('删除失败：' + data.msg);
            }
        } catch (err) {
            alert('网络错误，请重试');
            console.error(err);
        }
    });
});

// 5. 删除悄悄话功能
document.querySelectorAll('.delete-message-btn').forEach(btn => {
    btn.addEventListener('click', async () => {
        const confirmDelete = confirm('确定要删除这条悄悄话吗？删除后无法恢复！');
        if (!confirmDelete) return;
        
        const msgId = btn.getAttribute('data-msg-id');
        try {
            const res = await fetch(`/delete-message/${msgId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
            });
            const data = await res.json();
            
            if (data.status === 'success') {
                alert('悄悄话删除成功！');
                window.location.reload();
            } else {
                alert('删除失败：' + data.msg);
            }
        } catch (err) {
            alert('网络错误，请重试');
            console.error(err);
        }
    });
});

// 6. 爱情清单交互
document.getElementById('add-wish-btn').addEventListener('click', async () => {
    const content = document.getElementById('wish-input').value.trim();
    if (!content) {
        alert('请输入想一起做的事~');
        return;
    }
    
    try {
        const res = await fetch('/add-wish', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: `content=${encodeURIComponent(content)}`
        });
        const data = await res.json();
        
        if (data.status === 'success') {
            document.getElementById('wish-input').value = '';
            window.location.reload();
        } else {
            alert('添加失败：' + data.msg);
        }
    } catch (err) {
        alert('网络错误，请重试');
    }
});

document.querySelectorAll('.toggle-wish-btn').forEach(btn => {
    btn.addEventListener('click', async () => {
        const wishId = btn.getAttribute('data-wish-id');
        try {
            const res = await fetch(`/toggle-wish/${wishId}`, { method: 'POST' });
            const data = await res.json();
            
            if (data.status === 'success') {
                window.location.reload();
            } else {
                alert('操作失败：' + data.msg);
            }
        } catch (err) {
            alert('网络错误，请重试');
        }
    });
});

document.querySelectorAll('.delete-wish-btn').forEach(btn => {
    btn.addEventListener('click', async () => {
        const confirmDelete = confirm('确定要删除这条清单吗？');
        if (!confirmDelete) return;
        
        const wishId = btn.getAttribute('data-wish-id');
        try {
            const res = await fetch(`/delete-wish/${wishId}`, { method: 'POST' });
            const data = await res.json();
            
            if (data.status === 'success') {
                window.location.reload();
            } else {
                alert('删除失败：' + data.msg);
            }
        } catch (err) {
            alert('网络错误，请重试');
        }
    });
});

// 7. 情侣问答交互
let currentQuestion = '';

document.getElementById('get-question-btn').addEventListener('click', async () => {
    try {
        const res = await fetch('/get-random-question');
        const data = await res.json();
        
        if (data.status === 'success') {
            currentQuestion = data.question;
            document.getElementById('current-question').textContent = currentQuestion;
            document.getElementById('my-answer').value = '';
            document.getElementById('partner-answer').value = '';
        } else {
            alert('获取问题失败：' + data.msg);
        }
    } catch (err) {
        alert('网络错误，请重试');
    }
});

document.getElementById('save-answer-btn').addEventListener('click', async () => {
    if (!currentQuestion) {
        alert('请先获取一个问题~');
        return;
    }
    
    const myAnswer = document.getElementById('my-answer').value.trim();
    const partnerAnswer = document.getElementById('partner-answer').value.trim();
    
    if (!myAnswer && !partnerAnswer) {
        alert('至少填写一个答案哦~');
        return;
    }
    
    try {
        const formData = new URLSearchParams();
        formData.append('question', currentQuestion);
        if (myAnswer) formData.append('type', 'my');
        if (partnerAnswer) formData.append('type', 'partner');
        formData.append('answer', myAnswer || partnerAnswer);
        
        const res = await fetch('/save-answer', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: formData.toString()
        });
        const data = await res.json();
        
        if (data.status === 'success') {
            alert('答案保存成功！');
            window.location.reload();
        } else {
            alert('保存失败：' + data.msg);
        }
    } catch (err) {
        alert('网络错误，请重试');
    }
});

document.querySelectorAll('.delete-question-btn').forEach(btn => {
    btn.addEventListener('click', async () => {
        const confirmDelete = confirm('确定要删除这条问答记录吗？');
        if (!confirmDelete) return;
        
        const qId = btn.getAttribute('data-q-id');
        try {
            const res = await fetch(`/delete-question/${qId}`, { method: 'POST' });
            const data = await res.json();
            
            if (data.status === 'success') {
                window.location.reload();
            } else {
                alert('删除失败：' + data.msg);
            }
        } catch (err) {
            alert('网络错误，请重试');
        }
    });
});

// 8. 平滑滚动
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const targetId = this.getAttribute('href');
        const targetElement = document.querySelector(targetId);
        if (targetElement) {
            targetElement.scrollIntoView({ behavior: 'smooth' });
        }
    });
});

// 9. 页面加载动画
window.addEventListener('load', () => {
    document.querySelectorAll('.section').forEach((section, index) => {
        setTimeout(() => {
            section.style.opacity = '1';
            section.style.transform = 'translateY(0)';
        }, 100 * index);
    });
});