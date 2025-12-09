// 主JavaScript文件
document.addEventListener('DOMContentLoaded', function() {
    console.log('TaskMaster应用已加载');
    
    // 自动隐藏闪存消息
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
    
    // 表单验证增强
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            const submitButton = this.querySelector('button[type="submit"]');
            if (submitButton) {
                submitButton.disabled = true;
                submitButton.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> 处理中...';
            }
        });
    });
    
    // 回车键提交表单
    document.addEventListener('keydown', function(event) {
        if (event.key === 'Enter' && event.target.tagName !== 'TEXTAREA') {
            const activeElement = document.activeElement;
            if (activeElement && activeElement.form) {
                event.preventDefault();
                const submitButton = activeElement.form.querySelector('button[type="submit"]');
                if (submitButton) {
                    submitButton.click();
                }
            }
        }
    });
    
    // 任务完成状态切换反馈
    const toggleButtons = document.querySelectorAll('form[action*="toggle"] button');
    toggleButtons.forEach(button => {
        button.addEventListener('click', function() {
            const taskItem = this.closest('.list-group-item');
            if (taskItem) {
                taskItem.style.opacity = '0.7';
                setTimeout(() => {
                    taskItem.style.opacity = '1';
                }, 300);
            }
        });
    });
});