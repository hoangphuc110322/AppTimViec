import axios from "axios"

const BASE_URL = 'http://10.0.2.2:8000/'

export const endpoints = {
    'tin-tuyen-dung': '/tin-tuyen-dung/',
    'tin-tuyen-dung-chi-tiet':(jobId) => `/tin-tuyen-dung/${jobId}/`,
    'nop-cv':(jobId) => `/tin-tuyen-dung/${jobId}/ung-tuyen/`,
    'cong-ty': '/cong-ty/',
    'cong-ty-chi-tiet':(compId) => `/cong-ty/${compId}/`,
    'cong-ty-tin-tuyen-dung':(compId) => `/cong-ty/${compId}/tin-tuyen-dung/`,
    'cv': '/cv/',
    'xoa-cv':(cvId) => `/cv/${cvId}/`,
    'register': '/users/',
    'login': '/o/token/',
    'current-user': '/users/current-user/',
}

export const authApis = (token) => {
    return axios.create({
        baseURL: BASE_URL, 
        headers: {
            'Authorization': `Bearer ${token}`
        }
    });
}

export default axios.create({
    baseURL: BASE_URL
});